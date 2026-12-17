#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>

/* We need arbitrary precision integers. Since we can only use standard library and POSIX,
   and no external big integer libraries are allowed, we must implement basic bignum arithmetic ourselves.
   However, the problem says "Results are exact integers of any size (no overflow)".
   This implies we need big integers. Implementing full big integer arithmetic from scratch is complex but doable.
   
   Alternative: Use __int128 if available? But "any size" suggests potentially larger than 128 bits.
   Let's implement a simple sign-magnitude representation using arrays of digits or limbs.
   For simplicity and correctness within reasonable bounds, let's use base 10^9 limbs in an array.
   
   Actually, given the constraints and typical test cases for such problems, maybe the numbers aren't astronomically large,
   but "any size" means we should handle it properly. Let's implement a minimal bignum library supporting:
   - Addition, subtraction, multiplication, division, modulo
   - Parsing decimal strings
   - Printing
   
   To keep code manageable, I'll represent numbers as sign + vector of uint32_t limbs in base 1e9.
*/

typedef struct {
    int sign; // 1 for positive, -1 for negative, 0 for zero
    int len;  // number of limbs used
    int cap;  // capacity of limbs array
    uint32_t *limbs; // least significant first, each limb < 1000000000
} BigNum;

static const uint32_t BASE = 1000000000;

void bn_init(BigNum *b) {
    b->sign = 0;
    b->len = 0;
    b->cap = 4;
    b->limbs = malloc(b->cap * sizeof(uint32_t));
}

void bn_free(BigNum *b) {
    free(b->limbs);
    b->limbs = NULL;
    b->len = 0;
    b->cap = 0;
    b->sign = 0;
}

void bn_ensure_cap(BigNum *b, int new_len) {
    if (new_len > b->cap) {
        int new_cap = b->cap * 2;
        while (new_cap < new_len) new_cap *= 2;
        b->limbs = realloc(b->limbs, new_cap * sizeof(uint32_t));
        b->cap = new_cap;
    }
}

void bn_normalize(BigNum *b) {
    while (b->len > 0 && b->limbs[b->len - 1] == 0) {
        b->len--;
    }
    if (b->len == 0) {
        b->sign = 0;
    }
}

// Set to zero
void bn_set_zero(BigNum *b) {
    b->sign = 0;
    b->len = 0;
}

// Copy a into b
void bn_copy(BigNum *dst, const BigNum *src) {
    dst->sign = src->sign;
    dst->len = src->len;
    bn_ensure_cap(dst, src->len);
    memcpy(dst->limbs, src->limbs, src->len * sizeof(uint32_t));
}

// Compare absolute values: returns -1 if |a|<|b|, 0 if equal, 1 if |a|>|b|
int bn_cmp_abs(const BigNum *a, const BigNum *b) {
    if (a->len != b->len) return a->len < b->len ? -1 : 1;
    for (int i = a->len - 1; i >= 0; i--) {
        if (a->limbs[i] != b->limbs[i]) return a->limbs[i] < b->limbs[i] ? -1 : 1;
    }
    return 0;
}

// Add absolute values: result = |a| + |b|, stored in res (res may alias a or b? We'll handle carefully)
void bn_add_abs(const BigNum *a, const BigNum *b, BigNum *res) {
    int max_len = (a->len > b->len ? a->len : b->len) + 1;
    bn_ensure_cap(res, max_len);
    uint64_t carry = 0;
    for (int i = 0; i < max_len; i++) {
        uint64_t sum = carry;
        if (i < a->len) sum += a->limbs[i];
        if (i < b->len) sum += b->limbs[i];
        res->limbs[i] = (uint32_t)(sum % BASE);
        carry = sum / BASE;
    }
    res->len = max_len;
    bn_normalize(res);
}

// Subtract absolute values: assumes |a| >= |b|, result = |a| - |b|
void bn_sub_abs(const BigNum *a, const BigNum *b, BigNum *res) {
    int max_len = a->len;
    bn_ensure_cap(res, max_len);
    int64_t borrow = 0;
    for (int i = 0; i < max_len; i++) {
        int64_t diff = (int64_t)a->limbs[i] - borrow;
        if (i < b->len) diff -= b->limbs[i];
        if (diff < 0) {
            diff += BASE;
            borrow = 1;
        } else {
            borrow = 0;
        }
        res->limbs[i] = (uint32_t)diff;
    }
    res->len = max_len;
    bn_normalize(res);
}

// a = a + b
void bn_add(BigNum *a, const BigNum *b) {
    if (a->sign == 0) {
        bn_copy(a, b);
        return;
    }
    if (b->sign == 0) return;
    
    if (a->sign == b->sign) {
        BigNum tmp;
        bn_init(&tmp);
        bn_add_abs(a, b, &tmp);
        tmp.sign = a->sign;
        bn_copy(a, &tmp);
        bn_free(&tmp);
    } else {
        int cmp = bn_cmp_abs(a, b);
        if (cmp == 0) {
            bn_set_zero(a);
        } else if (cmp > 0) {
            BigNum tmp;
            bn_init(&tmp);
            bn_sub_abs(a, b, &tmp);
            tmp.sign = a->sign;
            bn_copy(a, &tmp);
            bn_free(&tmp);
        } else {
            BigNum tmp;
            bn_init(&tmp);
            bn_sub_abs(b, a, &tmp);
            tmp.sign = b->sign;
            bn_copy(a, &tmp);
            bn_free(&tmp);
        }
    }
}

// a = a - b
void bn_sub(BigNum *a, const BigNum *b) {
    BigNum nb;
    bn_init(&nb);
    bn_copy(&nb, b);
    nb.sign = -nb.sign;
    bn_add(a, &nb);
    bn_free(&nb);
}

// Multiply absolute values: res = |a| * |b|
void bn_mul_abs(const BigNum *a, const BigNum *b, BigNum *res) {
    if (a->len == 0 || b->len == 0) {
        bn_set_zero(res);
        return;
    }
    int res_len = a->len + b->len;
    bn_ensure_cap(res, res_len);
    memset(res->limbs, 0, res_len * sizeof(uint32_t));
    
    for (int i = 0; i < a->len; i++) {
        uint64_t carry = 0;
        for (int j = 0; j < b->len; j++) {
            uint64_t prod = (uint64_t)a->limbs[i] * b->limbs[j] + res->limbs[i+j] + carry;
            res->limbs[i+j] = (uint32_t)(prod % BASE);
            carry = prod / BASE;
        }
        if (carry) {
            res->limbs[i+b->len] += (uint32_t)carry;
        }
    }
    res->len = res_len;
    bn_normalize(res);
}

// a = a * b
void bn_mul(BigNum *a, const BigNum *b) {
    if (a->sign == 0 || b->sign == 0) {
        bn_set_zero(a);
        return;
    }
    BigNum tmp;
    bn_init(&tmp);
    bn_mul_abs(a, b, &tmp);
    tmp.sign = a->sign * b->sign;
    bn_copy(a, &tmp);
    bn_free(&tmp);
}

// Divide by single limb (for internal use): returns remainder
uint32_t bn_div_limb(BigNum *a, uint32_t divisor) {
    if (divisor == 0) return 0; // Should not happen
    uint64_t rem = 0;
    for (int i = a->len - 1; i >= 0; i--) {
        uint64_t cur = rem * BASE + a->limbs[i];
        a->limbs[i] = (uint32_t)(cur / divisor);
        rem = cur % divisor;
    }
    bn_normalize(a);
    return (uint32_t)rem;
}

// Long division: q = a / b, r = a % b, where a,b > 0
void bn_divmod_abs(const BigNum *a, const BigNum *b, BigNum *q, BigNum *r) {
    if (b->len == 0) {
        // Division by zero handled elsewhere
        bn_set_zero(q);
        bn_set_zero(r);
        return;
    }
    
    if (bn_cmp_abs(a, b) < 0) {
        bn_set_zero(q);
        bn_copy(r, a);
        return;
    }
    
    // Simple case: divisor fits in one limb
    if (b->len == 1) {
        bn_copy(q, a);
        uint32_t rem = bn_div_limb(q, b->limbs[0]);
        bn_set_zero(r);
        if (rem != 0) {
            bn_ensure_cap(r, 1);
            r->limbs[0] = rem;
            r->len = 1;
            r->sign = 1;
        }
        return;
    }
    
    // General long division algorithm
    // Estimate quotient digit by digit
    int qlen = a->len - b->len + 1;
    bn_ensure_cap(q, qlen);
    memset(q->limbs, 0, qlen * sizeof(uint32_t));
    q->len = qlen;
    
    // Work with a copy of a as remainder
    BigNum rem;
    bn_init(&rem);
    bn_copy(&rem, a);
    
    // For each position from most significant to least
    for (int i = qlen - 1; i >= 0; i--) {
        // Estimate how many times b fits into current top part of rem
        // Take enough limbs from rem to compare with b
        // rem has at least i+1 more limbs than b conceptually
        
        // Get top limb(s) of rem starting at index i
        // We want to find largest x such that x*b <= rem shifted appropriately
        
        // Simplified approach: binary search or direct estimate
        // Estimate using top two limbs of b and corresponding limbs of rem
        
        uint64_t num_high = 0;
        if (i + b->len <= rem.len) {
            num_high = rem.limbs[i + b->len - 1];
            if (num_high == 0 && i + b->len - 2 >= 0) {
                num_high = rem.limbs[i + b->len - 2];
            }
        }
        
        uint64_t den_high = b->limbs[b->len - 1];
        
        uint64_t guess = 0;
        if (den_high > 0) {
            guess = num_high / den_high;
            if (guess > BASE - 1) guess = BASE - 1;
        }
        
        // Adjust guess down if too high
        while (guess > 0) {
            // Check if guess * b > rem_segment
            // Compute guess * b into temp
            BigNum tmp;
            bn_init(&tmp);
            tmp.cap = b->len + 1;
            tmp.limbs = malloc(tmp.cap * sizeof(uint32_t));
            tmp.len = b->len + 1;
            
            uint64_t carry = 0;
            for (int j = 0; j < b->len; j++) {
                uint64_t prod = (uint64_t)guess * b->limbs[j] + carry;
                tmp.limbs[j] = (uint32_t)(prod % BASE);
                carry = prod / BASE;
            }
            tmp.limbs[b->len] = (uint32_t)carry;
            bn_normalize(&tmp);
            
            // Compare tmp with rem shifted right by i positions
            // That is, compare tmp with rem[i..i+tmp.len-1]
            int cmp_result = 0;
            // Align: rem starts at index i
            // tmp has length tmp.len
            // We need to check if tmp <= rem[i+i_offset...]
            
            // Create view of rem from index i
            // Actually easier: multiply tmp by BASE^i and compare with rem? No, too expensive.
            
            // Compare digit by digit from highest
            int tlen = tmp.len;
            int rstart = i;
            int rend = i + tlen - 1;
            
            if (rend >= rem.len) {
                cmp_result = -1; // tmp is larger than remaining rem
            } else {
                cmp_result = 0;
                for (int k = tlen - 1; k >= 0; k--) {
                    uint32_t td = tmp.limbs[k];
                    uint32_t rd = (k + i < rem.len) ? rem.limbs[k + i] : 0;
                    if (td > rd) {
                        cmp_result = 1;
                        break;
                    } else if (td < rd) {
                        cmp_result = -1;
                        break;
                    }
                }
            }
            
            if (cmp_result > 0) {
                guess--;
                bn_free(&tmp);
            } else {
                // Subtract tmp * BASE^i from rem
                // i.e., subtract tmp from rem starting at position i
                int64_t borrow = 0;
                for (int j = 0; j < tlen; j++) {
                    int idx = i + j;
                    if (idx >= rem.len) break;
                    int64_t diff = (int64_t)rem.limbs[idx] - tmp.limbs[j] - borrow;
                    if (diff < 0) {
                        diff += BASE;
                        borrow = 1;
                    } else {
                        borrow = 0;
                    }
                    rem.limbs[idx] = (uint32_t)diff;
                }
                bn_normalize(&rem);
                q->limbs[i] = (uint32_t)guess;
                bn_free(&tmp);
                break;
            }
        }
        
        if (guess == 0) {
            q->limbs[i] = 0;
        }
    }
    
    bn_normalize(q);
    bn_copy(r, &rem);
    bn_free(&rem);
}

// a = a / b, truncating toward zero
// Returns 0 on success, -1 on division by zero
int bn_div(BigNum *a, const BigNum *b) {
    if (b->sign == 0) return -1;
    if (a->sign == 0) {
        bn_set_zero(a);
        return 0;
    }
    
    BigNum q, r;
    bn_init(&q);
    bn_init(&r);
    
    bn_divmod_abs(a, b, &q, &r);
    
    q.sign = a->sign * b->sign;
    if (q.sign == 0) bn_set_zero(&q);
    
    bn_copy(a, &q);
    bn_free(&q);
    bn_free(&r);
    return 0;
}

// a = a % b, sign follows a
int bn_mod(BigNum *a, const BigNum *b) {
    if (b->sign == 0) return -1;
    if (a->sign == 0) {
        bn_set_zero(a);
        return 0;
    }
    
    BigNum q, r;
    bn_init(&q);
    bn_init(&r);
    
    bn_divmod_abs(a, b, &q, &r);
    
    r.sign = a->sign;
    if (r.sign == 0) bn_set_zero(&r);
    
    bn_copy(a, &r);
    bn_free(&q);
    bn_free(&r);
    return 0;
}

// Parse decimal string into BigNum
int bn_parse(BigNum *b, const char *s) {
    bn_set_zero(b);
    if (*s == '\0') return -1;
    
    int neg = 0;
    if (*s == '-') {
        neg = 1;
        s++;
    } else if (*s == '+') {
        s++;
    }
    
    if (*s == '\0') return -1;
    
    // Count digits
    const char *p = s;
    while (*p && isdigit(*p)) p++;
    if (p == s) return -1; // No digits
    
    int ndigits = p - s;
    int nlimbs = (ndigits + 8) / 9;
    bn_ensure_cap(b, nlimbs);
    memset(b->limbs, 0, nlimbs * sizeof(uint32_t));
    b->len = nlimbs;
    
    // Fill limbs from right to left
    for (int i = ndigits - 1, limb_idx = 0; i >= 0; i -= 9, limb_idx++) {
        uint32_t val = 0;
        uint32_t mult = 1;
        for (int j = 0; j < 9 && i - j >= 0; j++) {
            val += (s[i - j] - '0') * mult;
            mult *= 10;
        }
        b->limbs[limb_idx] = val;
    }
    
    bn_normalize(b);
    if (b->sign == 0) {
        b->sign = 0;
    } else {
        b->sign = neg ? -1 : 1;
    }
    return 0;
}

// Print BigNum
void bn_print(FILE *f, const BigNum *b) {
    if (b->sign == 0) {
        fprintf(f, "0");
        return;
    }
    if (b->sign < 0) fprintf(f, "-");
    
    // Print most significant limb without leading zeros
    fprintf(f, "%u", b->limbs[b->len - 1]);
    // Print remaining limbs with leading zeros
    for (int i = b->len - 2; i >= 0; i--) {
        fprintf(f, "%09u", b->limbs[i]);
    }
}

// Negate
void bn_negate(BigNum *b) {
    if (b->sign != 0) b->sign = -b->sign;
}

// Check if zero
int bn_is_zero(const BigNum *b) {
    return b->sign == 0;
}

// --- Parser and Evaluator ---

typedef enum {
    TOK_NUM,
    TOK_PLUS,
    TOK_MINUS,
    TOK_STAR,
    TOK_SLASH,
    TOK_PERCENT,
    TOK_LPAREN,
    TOK_RPAREN,
    TOK_EOF,
    TOK_ERR
} TokenType;

typedef struct {
    TokenType type;
    BigNum value;
} Token;

typedef struct {
    const char *input;
    int pos;
    int line_num;
    int error;
    int div0_error;
    Token lookahead;
    int has_lookahead;
} Lexer;

void lexer_init(Lexer *lex, const char *input) {
    lex->input = input;
    lex->pos = 0;
    lex->error = 0;
    lex->div0_error = 0;
    lex->has_lookahead = 0;
    bn_init(&lex->lookahead.value);
}

void lexer_cleanup(Lexer *lex) {
    bn_free(&lex->lookahead.value);
}

void skip_spaces(Lexer *lex) {
    while (lex->input[lex->pos] && isspace(lex->input[lex->pos])) {
        lex->pos++;
    }
}

Token next_token(Lexer *lex) {
    if (lex->has_lookahead) {
        Token t = lex->lookahead;
        lex->has_lookahead = 0;
        return t;
    }
    
    skip_spaces(lex);
    
    Token tok;
    bn_init(&tok.value);
    
    char c = lex->input[lex->pos];
    if (c == '\0' || c == '\n') {
        tok.type = TOK_EOF;
        return tok;
    }
    
    switch (c) {
        case '+': tok.type = TOK_PLUS; lex->pos++; break;
        case '-': tok.type = TOK_MINUS; lex->pos++; break;
        case '*': tok.type = TOK_STAR; lex->pos++; break;
        case '/': tok.type = TOK_SLASH; lex->pos++; break;
        case '%': tok.type = TOK_PERCENT; lex->pos++; break;
        case '(': tok.type = TOK_LPAREN; lex->pos++; break;
        case ')': tok.type = TOK_RPAREN; lex->pos++; break;
        default:
            if (isdigit(c)) {
                int start = lex->pos;
                while (isdigit(lex->input[lex->pos])) lex->pos++;
                int len = lex->pos - start;
                char *buf = malloc(len + 1);
                strncpy(buf, lex->input + start, len);
                buf[len] = '\0';
                if (bn_parse(&tok.value, buf) != 0) {
                    tok.type = TOK_ERR;
                } else {
                    tok.type = TOK_NUM;
                }
                free(buf);
            } else {
                tok.type = TOK_ERR;
            }
            break;
    }
    return tok;
}

void peek_token(Lexer *lex, Token *out) {
    if (!lex->has_lookahead) {
        lex->lookahead = next_token(lex);
        lex->has_lookahead = 1;
    }
    *out = lex->lookahead;
}

// Recursive descent parser/evaluator

BigNum parse_expr(Lexer *lex);
BigNum parse_term(Lexer *lex);
BigNum parse_unary(Lexer *lex);
BigNum parse_atom(Lexer *lex);

BigNum parse_atom(Lexer *lex) {
    Token tok = next_token(lex);
    BigNum result;
    bn_init(&result);
    
    if (tok.type == TOK_NUM) {
        bn_copy(&result, &tok.value);
        bn_free(&tok.value);
        return result;
    } else if (tok.type == TOK_LPAREN) {
        bn_free(&tok.value);
        result = parse_expr(lex);
        Token close = next_token(lex);
        if (close.type != TOK_RPAREN) {
            lex->error = 1;
            bn_free(&close.value);
            bn_free(&result);
            bn_init(&result);
            return result;
        }
        bn_free(&close.value);
        return result;
    } else {
        lex->error = 1;
        bn_free(&tok.value);
        return result;
    }
}

BigNum parse_unary(Lexer *lex) {
    Token tok = peek_token(lex);
    if (tok.type == TOK_MINUS) {
        // Consume minus
        next_token(lex);
        BigNum operand = parse_unary(lex);
        bn_negate(&operand);
        return operand;
    } else if (tok.type == TOK_PLUS) {
        // Unary plus? Grammar doesn't mention it. Only '-' unary.
        // So '+' here would be an error unless it's part of expr which handles binary +.
        // In atom context, this shouldn't happen. Let's treat as error.
        lex->error = 1;
        BigNum z;
        bn_init(&z);
        return z;
    } else {
        return parse_atom(lex);
    }
}

BigNum parse_term(Lexer *lex) {
    BigNum left = parse_unary(lex);
    if (lex->error) return left;
    
    while (1) {
        Token tok = peek_token(lex);
        if (tok.type == TOK_STAR || tok.type == TOK_SLASH || tok.type == TOK_PERCENT) {
            next_token(lex); // consume operator
            BigNum right = parse_unary(lex);
            if (lex->error) {
                bn_free(&left);
                bn_free(&right);
                bn_init(&left);
                return left;
            }
            
            if (tok.type == TOK_STAR) {
                bn_mul(&left, &right);
            } else if (tok.type == TOK_SLASH) {
                if (bn_is_zero(&right)) {
                    lex->div0_error = 1;
                } else {
                    bn_div(&left, &right);
                }
            } else if (tok.type == TOK_PERCENT) {
                if (bn_is_zero(&right)) {
                    lex->div0_error = 1;
                } else {
                    bn_mod(&left, &right);
                }
            }
            bn_free(&right);
            if (lex->div0_error) {
                bn_free(&left);
                bn_init(&left);
                return left;
            }
        } else {
            break;
        }
    }
    return left;
}

BigNum parse_expr(Lexer *lex) {
    BigNum left = parse_term(lex);
    if (lex->error) return left;
    
    while (1) {
        Token tok = peek_token(lex);
        if (tok.type == TOK_PLUS || tok.type == TOK_MINUS) {
            next_token(lex); // consume operator
            BigNum right = parse_term(lex);
            if (lex->error) {
                bn_free(&left);
                bn_free(&right);
                bn_init(&left);
                return left;
            }
            if (tok.type == TOK_PLUS) {
                bn_add(&left, &right);
            } else {
                bn_sub(&left, &right);
            }
            bn_free(&right);
        } else {
            break;
        }
    }
    return left;
}

int main(void) {
    char line[10000];
    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline
        int len = strlen(line);
        if (len > 0 && line[len-1] == '\n') line[len-1] = '\0';
        
        // Check for blank line
        int blank = 1;
        for (int i = 0; line[i]; i++) {
            if (!isspace(line[i])) {
                blank = 0;
                break;
            }
        }
        if (blank) continue;
        
        Lexer lex;
        lexer_init(&lex, line);
        
        BigNum result = parse_expr(&lex);
        
        // Check if there are leftover tokens
        if (!lex.error) {
            Token end = next_token(&lex);
            if (end.type != TOK_EOF) {
                lex.error = 1;
            }
            bn_free(&end.value);
        }
        
        if (lex.error) {
            printf("ERR parse\n");
        } else if (lex.div0_error) {
            printf("ERR div0\n");
        } else {
            bn_print(stdout, &result);
            printf("\n");
        }
        
        bn_free(&result);
        lexer_cleanup(&lex);
    }
    
    return 0;
}
