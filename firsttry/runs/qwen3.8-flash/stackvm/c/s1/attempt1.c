```c
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>

/* Big integer implementation using base 10^9 limbs, sign-magnitude representation */

typedef struct {
    int sign; /* -1, 0, or +1 */
    size_t len; /* number of limbs (0 means value is 0) */
    uint32_t *limbs; /* little-endian: limbs[0] is least significant */
} bigint;

static const uint32_t BASE = 1000000000;

/* Helper to ensure capacity */
static void bi_ensure(bigint *b, size_t cap) {
    if (cap <= b->len) return;
    b->limbs = realloc(b->limbs, cap * sizeof(uint32_t));
    if (!b->limbs) { fprintf(stderr, "OOM\n"); exit(1); }
    for (size_t i = b->len; i < cap; i++) b->limbs[i] = 0;
}

/* Normalize: remove leading zero limbs and set sign=0 if all zero */
static void bi_normalize(bigint *b) {
    while (b->len > 0 && b->limbs[b->len - 1] == 0) b->len--;
    if (b->len == 0) b->sign = 0;
}

/* Parse decimal string into bigint. Returns 0 on success, -1 on failure. */
static int bi_parse(const char *s, bigint *out) {
    out->sign = 1;
    out->len = 0;
    out->limbs = NULL;

    if (*s == '\0') return -1;

    int neg = 0;
    if (*s == '-') { neg = 1; s++; }
    else if (*s == '+') { s++; }

    if (*s == '\0') return -1;

    /* Check that remaining chars are digits */
    const char *p = s;
    while (*p) {
        if (!isdigit((unsigned char)*p)) return -1;
        p++;
    }

    /* Process digits in chunks from right to left, 9 at a time */
    size_t ndigits = strlen(s);
    /* We'll build limbs by reading groups of up to 9 digits from the right */
    size_t pos = ndigits;
    while (pos > 0) {
        size_t start = (pos >= 9) ? pos - 9 : 0;
        size_t chunk_len = pos - start;
        /* Read chunk as integer */
        uint64_t val = 0;
        for (size_t i = start; i < pos; i++) {
            val = val * 10 + (s[i] - '0');
        }
        /* Multiply current bigint by 10^chunk_len and add val */
        /* But easier: process digit by digit from left to right */
        /* Let me redo: parse from left to right, multiplying by 10 and adding digit */
        break; /* fallback to simpler approach below */
    }

    /* Simpler: parse from left to right */
    free(out->limbs);
    out->limbs = NULL;
    out->len = 0;
    out->sign = neg ? -1 : 1;

    for (const char *q = s; *q; q++) {
        /* multiply by 10 */
        bi_ensure(out, out->len + 1);
        uint64_t carry = 0;
        for (size_t i = 0; i < out->len; i++) {
            uint64_t prod = (uint64_t)out->limbs[i] * 10 + carry;
            out->limbs[i] = (uint32_t)(prod % BASE);
            carry = prod / BASE;
        }
        if (carry) {
            out->limbs[out->len++] = (uint32_t)carry;
        }
        /* add digit */
        uint64_t d = *q - '0';
        if (d == 0) continue;
        bi_ensure(out, out->len + 1);
        carry = d;
        for (size_t i = 0; i < out->len && carry; i++) {
            uint64_t sum = (uint64_t)out->limbs[i] + carry;
            out->limbs[i] = (uint32_t)(sum % BASE);
            carry = sum / BASE;
        }
        if (carry) {
            out->limbs[out->len++] = (uint32_t)carry;
        }
    }

    bi_normalize(out);
    if (out->len == 0) out->sign = 0;
    return 0;
}

/* Free bigint internals */
static void bi_free(bigint *b) {
    free(b->limbs);
    b->limbs = NULL;
    b->len = 0;
    b->sign = 0;
}

/* Copy src to dst */
static void bi_copy(bigint *dst, const bigint *src) {
    bi_free(dst);
    dst->sign = src->sign;
    dst->len = src->len;
    if (src->len > 0) {
        dst->limbs = malloc(src->len * sizeof(uint32_t));
        if (!dst->limbs) { fprintf(stderr, "OOM\n"); exit(1); }
        memcpy(dst->limbs, src->limbs, src->len * sizeof(uint32_t));
    } else {
        dst->limbs = NULL;
    }
}

/* Compare absolute values: returns -1 if |a|<|b|, 0 if equal, 1 if |a|>|b| */
static int bi_cmp_abs(const bigint *a, const bigint *b) {
    if (a->len != b->len) return a->len < b->len ? -1 : 1;
    for (size_t i = a->len; i-- > 0;) {
        if (a->limbs[i] != b->limbs[i]) return a->limbs[i] < b->limbs[i] ? -1 : 1;
    }
    return 0;
}

/* Add absolute values: result = |a| + |b|. Caller must ensure result has enough space. */
static void bi_add_abs(bigint *result, const bigint *a, const bigint *b) {
    size_t max_len = (a->len > b->len ? a->len : b->len) + 1;
    bi_ensure(result, max_len);
    uint64_t carry = 0;
    for (size_t i = 0; i < max_len; i++) {
        uint64_t va = (i < a->len) ? a->limbs[i] : 0;
        uint64_t vb = (i < b->len) ? b->limbs[i] : 0;
        uint64_t sum = va + vb + carry;
        result->limbs[i] = (uint32_t)(sum % BASE);
        carry = sum / BASE;
    }
    result->len = max_len;
    bi_normalize(result);
}

/* Subtract absolute values where |a| >= |b|: result = |a| - |b| */
static void bi_sub_abs(bigint *result, const bigint *a, const bigint *b) {
    size_t max_len = a->len;
    bi_ensure(result, max_len);
    int64_t borrow = 0;
    for (size_t i = 0; i < max_len; i++) {
        int64_t va = (i < a->len) ? (int64_t)a->limbs[i] : 0;
        int64_t vb = (i < b->len) ? (int64_t)b->limbs[i] : 0;
        int64_t diff = va - vb - borrow;
        if (diff < 0) {
            diff += BASE;
            borrow = 1;
        } else {
            borrow = 0;
        }
        result->limbs[i] = (uint32_t)diff;
    }
    result->len = max_len;
    bi_normalize(result);
}

/* Addition: result = a + b */
static void bi_add(bigint *result, const bigint *a, const bigint *b) {
    if (a->sign == 0) { bi_copy(result, b); return; }
    if (b->sign == 0) { bi_copy(result, a); return; }

    if (a->sign == b->sign) {
        /* Same sign: add magnitudes, keep sign */
        bi_add_abs(result, a, b);
        result->sign = a->sign;
    } else {
        /* Different signs: subtract smaller magnitude from larger */
        int cmp = bi_cmp_abs(a, b);
        if (cmp == 0) {
            result->sign = 0;
            result->len = 0;
            bi_ensure(result, 0);
        } else if (cmp > 0) {
            /* |a| > |b| */
            bi_sub_abs(result, a, b);
            result->sign = a->sign;
        } else {
            /* |b| > |a| */
            bi_sub_abs(result, b, a);
            result->sign = b->sign;
        }
    }
    if (result->len == 0) result->sign = 0;
}

/* Negate */
static void bi_neg(bigint *result, const bigint *a) {
    bi_copy(result, a);
    if (result->sign != 0) result->sign = -result->sign;
}

/* Subtraction: result = a - b */
static void bi_sub(bigint *result, const bigint *a, const bigint *b) {
    bigint nb;
    bi_neg(&nb, b);
    bi_add(result, a, &nb);
    bi_free(&nb);
}

/* Multiplication: result = a * b */
static void bi_mul(bigint *result, const bigint *a, const bigint *b) {
    if (a->sign == 0 || b->sign == 0) {
        result->sign = 0;
        result->len = 0;
        bi_ensure(result, 0);
        return;
    }
    size_t new_len = a->len + b->len;
    bi_ensure(result, new_len);
    memset(result->limbs, 0, new_len * sizeof(uint32_t));
    result->len = new_len;

    for (size_t i = 0; i < a->len; i++) {
        uint64_t carry = 0;
        for (size_t j = 0; j < b->len; j++) {
            uint64_t prod = (uint64_t)a->limbs[i] * b->limbs[j] + result->limbs[i+j] + carry;
            result->limbs[i+j] = (uint32_t)(prod % BASE);
            carry = prod / BASE;
        }
        if (carry) {
            result->limbs[i + b->len] += (uint32_t)carry;
            /* Propagate potential overflow */
            size_t k = i + b->len;
            while (k < new_len && result->limbs[k] >= BASE) {
                result->limbs[k] -= BASE;
                result->limbs[k+1]++;
                k++;
            }
        }
    }
    result->sign = a->sign * b->sign;
    bi_normalize(result);
    if (result->len == 0) result->sign = 0;
}

/* Divide abs(a) by abs(b), both non-zero. Sets quotient and remainder (abs). 
   Uses long division. Assumes |a| >= 0, |b| > 0. */
static void bi_divmod_abs(bigint *quotient, bigint *remainder, const bigint *a, const bigint *b) {
    /* Simple schoolbook long division for big integers */
    /* First handle case where |a| < |b| */
    if (bi_cmp_abs(a, b) < 0) {
        quotient->sign = 0; quotient->len = 0; bi_ensure(quotient, 0);
        bi_copy(remainder, a);
        return;
    }

    /* We need to compute a / b. Use repeated subtraction with shifts? 
       Better: use Knuth's algorithm or simple digit-by-digit from most significant limb.
       
       For simplicity and correctness, let's use a different approach:
       Convert to binary? Too complex.
       
       Let's do long division limb by limb from the top.
       Actually, implementing efficient big division is tricky. Let's use a simpler but correct method:
       Repeatedly estimate each limb of the quotient from most significant to least.
       
       Alternative: use the fact that we can do it via repeated subtraction scaled by powers of BASE.
       
       Let me implement a straightforward long division similar to how you'd do it by hand in base 10^9.
    */
    
    /* We'll compute quotient limb by limb starting from the most significant position. */
    /* This is complex. Let's use an alternative: convert both to double for estimation, then adjust. */
    
    /* For robustness, let's implement division using repeated subtraction of shifted divisor. 
       But that's O(n*m) which might be slow for very large numbers. Given this is a stack machine test,
       numbers probably aren't astronomically large. Let's try a simpler approach first. */
    
    /* Actually, let's just implement basic long division properly. */
    
    /* Initialize quotient and remainder to zero */
    quotient->sign = 1;
    quotient->len = 0;
    bi_ensure(quotient, a->len);
    memset(quotient->limbs, 0, a->len * sizeof(uint32_t));
    
    remainder->sign = 1;
    remainder->len = 0;
    bi_ensure(remainder, 1);
    remainder->limbs[0] = 0;
    remainder->len = 1;
    bi_normalize(remainder);
    
    /* Process limbs of a from most significant to least */
    for (size_t i = a->len; i-- > 0;) {
        /* Shift remainder left by one limb (multiply by BASE) and add a->limbs[i] */
        /* rem = rem * BASE + a->limbs[i] */
        size_t rlen = remainder->len;
        bi_ensure(remainder, rlen + 1);
        /* Shift limbs up */
        for (size_t j = rlen; j-- > 0;) {
            remainder->limbs[j+1] = remainder->limbs[j];
        }
        remainder->limbs[0] = a->limbs[i];
        remainder->len = rlen + 1;
        
        /* Now find largest q such that q * b <= remainder */
        /* Binary search for q in [0, BASE-1] */
        uint32_t lo = 0, hi = BASE - 1;
        uint32_t best_q = 0;
        
        while (lo <= hi) {
            uint32_t mid = lo + (hi - lo) / 2;
            /* Compute mid * b */
            bigint temp;
            temp.sign = 1;
            temp.len = b->len + 1;
            bi_ensure(&temp, temp.len);
            memset(temp.limbs, 0, temp.len * sizeof(uint32_t));
            
            uint64_t carry = 0;
            for (size_t j = 0; j < b->len; j++) {
                uint64_t prod = (uint64_t)mid * b->limbs[j] + carry;
                temp.limbs[j] = (uint32_t)(prod % BASE);
                carry = prod / BASE;
            }
            if (carry) {
                temp.limbs[b->len] = (uint32_t)carry;
            }
            bi_normalize(&temp);
            
            int cmp = bi_cmp_abs(&temp, remainder);
            if (cmp <= 0) {
                best_q = mid;
                lo = mid + 1;
            } else {
                if (mid == 0) break;
                hi = mid - 1;
            }
            bi_free(&temp);
        }
        
        /* Subtract best_q * b from remainder */
        if (best_q > 0) {
            bigint temp;
            temp.sign = 1;
            temp.len = b->len + 1;
            bi_ensure(&temp, temp.len);
            memset(temp.limbs, 0, temp.len * sizeof(uint32_t));
            
            uint64_t carry = 0;
            for (size_t j = 0; j < b->len; j++) {
                uint64_t prod = (uint64_t)best_q * b->limbs[j] + carry;
                temp.limbs[j] = (uint32_t)(prod % BASE);
                carry = prod / BASE;
            }
            if (carry) {
                temp.limbs[b->len] = (uint32_t)carry;
            }
            bi_normalize(&temp);
            
            /* remainder = remainder - temp */
            bigint new_rem;
            bi_sub_abs(&new_rem, remainder, &temp);
            bi_copy(remainder, &new_rem);
            bi_free(&new_rem);
            bi_free(&temp);
        }
        
        quotient->limbs[i] = best_q;
    }
    
    quotient->len = a->len;
    bi_normalize(quotient);
    if (quotient->len == 0) quotient->sign = 0;
    if (remainder->len == 0) remainder->sign = 0;
}

/* Division and modulo with truncation toward zero for quotient, remainder has sign of dividend */
static void bi_divmod(bigint *q, bigint *r, const bigint *a, const bigint *b) {
    if (b->sign == 0) {
        /* Division by zero - caller should check */
        q->sign = 0; q->len = 0; bi_ensure(q, 0);
        r->sign = 0; r->len = 0; bi_ensure(r, 0);
        return;
    }
    
    bigint abs_a, abs_b, abs_q, abs_r;
    abs_a.sign = 1; abs_a.len = a->len; bi_ensure(&abs_a, a->len);
    if (a->len > 0) memcpy(abs_a.limbs, a->limbs, a->len * sizeof(uint32_t));
    abs_b.sign = 1; abs_b.len = b->len; bi_ensure(&abs_b, b->len);
    if (b->len > 0) memcpy(abs_b.limbs, b->limbs, b->len * sizeof(uint32_t));
    
    bi_divmod_abs(&abs_q, &abs_r, &abs_a, &abs_b);
    
    /* Truncate toward zero: quotient sign = sign(a) * sign(b) */
    q->sign = (a->sign * b->sign);
    if (abs_q.len == 0) q->sign = 0;
    q->len = abs_q.len;
    bi_ensure(q, abs_q.len);
    if (abs_q.len > 0) memcpy(q->limbs, abs_q.limbs, abs_q.len * sizeof(uint32_t));
    
    /* Remainder sign = sign(a) */
    r->sign = a->sign;
    if (abs_r.len == 0) r->sign = 0;
    r->len = abs_r.len;
    bi_ensure(r, abs_r.len);
    if (abs_r.len > 0) memcpy(r->limbs, abs_r.limbs, abs_r.len * sizeof(uint32_t));
    
    bi_free(&abs_a); bi_free(&abs_b); bi_free(&abs_q); bi_free(&abs_r);
}

/* Print bigint to stdout */
static void bi_print(const bigint *b) {
    if (b->sign == 0 || b->len == 0) {
        printf("0\n");
        return;
    }
    if (b->sign < 0) putchar('-');
    /* Print most significant limb without padding, then rest with 9-digit padding */
    printf("%u", b->limbs[b->len - 1]);
    for (size_t i = b->len - 1; i-- > 0;) {
        printf("%09u", b->limbs[i]);
    }
    putchar('\n');
}

/* Comparison helpers */
static int bi_lt(const bigint *a, const bigint *b) {
    if (a->sign != b->sign) {
        if (a->sign < b->sign) return 1;
        return 0;
    }
    if (a->sign == 0) return 0;
    int cmp = bi_cmp_abs(a, b);
    if (a->sign > 0) return cmp < 0;
    else return cmp > 0;
}

static int bi_eq(const bigint *a, const bigint *b) {
    if (a->sign != b->sign) return 0;
    if (a->sign == 0) return 1;
    return bi_cmp_abs(a, b) == 0;
}

/* Stack for values */
#define STACK_SIZE 1000000
static bigint stack_vals[STACK_SIZE];
static int stack_top = 0;

/* Call stack */
#define CALL_STACK_SIZE 1001
static int call_stack[CALL_STACK_SIZE];
static int call_top = 0;

/* Instructions storage */
typedef enum {
    OP_PUSH, OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_MOD,
    OP_LT, OP_EQ, OP_DUP, OP_SWAP, OP_OVER, OP_DROP,
    OP_PRINT, OP_JMP, OP_JZ, OP_CALL, OP_RET, OP_HALT,
    OP_NUM_OPS
} opcode_t;

typedef struct {
    opcode_t op;
    bigint push_val; /* only used for PUSH */
    int label_idx; /* index into labels array, for JMP/JZ/CALL */
} instr_t;

#define MAX_INSTRS 100000
static instr_t instructions[MAX_INSTRS];
static int num_instrs = 0;

#define MAX_LABELS 100000
static char labels[MAX_LABELS][256];
static int label_pos[MAX_LABELS]; /* instruction index */
static int num_labels = 0;

/* Find label index, returns -1 if not found */
static int find_label(const char *name) {
    for (int i = 0; i < num_labels; i++) {
        if (strcmp(labels[i], name) == 0) return i;
    }
    return -1;
}

/* Add label, returns index */
static int add_label(const char *name, int pos) {
    if (find_label(name) >= 0) return -1; /* duplicate */
    strncpy(labels[num_labels], name, 255);
    labels[num_labels][255] = '\0';
    label_pos[num_labels] = pos;
    return num_labels++;
}

/* Trim whitespace from both ends */
static char* trim(char *s) {
    while (*s && isspace((unsigned char)*s)) s++;
    char *end = s + strlen(s) - 1;
    while (end > s && isspace((unsigned char)*end)) end--;
    *(end + 1) = '\0';
    return s;
}

/* Remove comment: everything from # onwards */
static void strip_comment(char *s) {
    char *hash = strchr(s, '#');
    if (hash) *hash = '\0';
}

/* Parse a line into tokens. Returns number of tokens, fills tok[]. */
#define MAX_TOKENS 10
static int tokenize(char *line, char *tok[], int max_tok) {
    int n = 0;
    char *saveptr;
    char *token = strtok_r(line, " \t", &saveptr);
    while (token && n < max_tok) {
        tok[n++] = token;
        token = strtok_r(NULL, " \t", &saveptr);
    }
    return n;
}

/* Validate program */
static int validate_program(void) {
    /* Check for duplicate labels first - done during parsing */
    /* Then scan instructions in order for bad instruction or unknown label */
    for (int i = 0; i < num_instrs; i++) {
        switch (instructions[i].op) {
            case OP_PUSH:
                break;
            case OP_ADD: case OP_SUB: case OP_MUL:
            case OP_DIV: case OP_MOD:
            case OP_LT: case OP_EQ:
            case OP_DUP: case OP_SWAP: case OP_OVER: case OP_DROP:
            case OP_PRINT: case OP_RET: case OP_HALT:
                break;
            case OP_JMP: case OP_JZ: case OP_CALL:
                if (instructions[i].label_idx < 0) {
                    printf("ERR unknown label\n");
                    return -1;
                }
                break;
            default:
                printf("ERR bad instruction\n");
                return -1;
        }
    }
    return 0;
}

/* Execute program */
static void execute(void) {
    int pc = 0;
    int steps = 0;
    
    while (pc >= 0 && pc < num_instrs) {
        if (++steps > 100000) {
            printf("ERR step limit\n");
            return;
        }
        
        instr_t *ins = &instructions[pc];
        
        switch (ins->op) {
            case OP_PUSH:
                if (stack_top >= STACK_SIZE) { printf("ERR stack underflow\n"); return; }
                bi_copy(&stack_vals[stack_top++], &ins->push_val);
                pc++;
                break;
                
            case OP_ADD:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint b = stack_vals[--stack_top];
                    bigint a = stack_vals[--stack_top];
                    bigint res;
                    bi_add(&res, &a, &b);
                    bi_copy(&stack_vals[stack_top++], &res);
                    bi_free(&a); bi_free(&b); bi_free(&res);
                }
                pc++;
                break;
                
            case OP_SUB:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint b = stack_vals[--stack_top];
                    bigint a = stack_vals[--stack_top];
                    bigint res;
                    bi_sub(&res, &a, &b);
                    bi_copy(&stack_vals[stack_top++], &res);
                    bi_free(&a); bi_free(&b); bi_free(&res);
                }
                pc++;
                break;
                
            case OP_MUL:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint b = stack_vals[--stack_top];
                    bigint a = stack_vals[--stack_top];
                    bigint res;
                    bi_mul(&res, &a, &b);
                    bi_copy(&stack_vals[stack_top++], &res);
                    bi_free(&a); bi_free(&b); bi_free(&res);
                }
                pc++;
                break;
                
            case OP_DIV:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint b = stack_vals[--stack_top];
                    bigint a = stack_vals[--stack_top];
                    if (b.sign == 0 || b.len == 0) {
                        printf("ERR division by zero\n");
                        bi_free(&a); bi_free(&b);
                        return;
                    }
                    bigint q, r;
                    bi_divmod(&q, &r, &a, &b);
                    bi_copy(&stack_vals[stack_top++], &q);
                    bi_free(&a); bi_free(&b); bi_free(&q); bi_free(&r);
                }
                pc++;
                break;
                
            case OP_MOD:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint b = stack_vals[--stack_top];
                    bigint a = stack_vals[--stack_top];
                    if (b.sign == 0 || b.len == 0) {
                        printf("ERR division by zero\n");
                        bi_free(&a); bi_free(&b);
                        return;
                    }
                    bigint q, r;
                    bi_divmod(&q, &r, &a, &b);
                    bi_copy(&stack_vals[stack_top++], &r);
                    bi_free(&a); bi_free(&b); bi_free(&q); bi_free(&r);
                }
                pc++;
                break;
                
            case OP_LT:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint b = stack_vals[--stack_top];
                    bigint a = stack_vals[--stack_top];
                    bigint res;
                    res.sign = 1; res.len = 1;
                    bi_ensure(&res, 1);
                    res.limbs[0] = bi_lt(&a, &b) ? 1 : 0;
                    if (res.limbs[0] == 0) res.sign = 0;
                    bi_copy(&stack_vals[stack_top++], &res);
                    bi_free(&a); bi_free(&b); bi_free(&res);
                }
                pc++;
                break;
                
            case OP_EQ:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint b = stack_vals[--stack_top];
                    bigint a = stack_vals[--stack_top];
                    bigint res;
                    res.sign = 1; res.len = 1;
                    bi_ensure(&res, 1);
                    res.limbs[0] = bi_eq(&a, &b) ? 1 : 0;
                    if (res.limbs[0] == 0) res.sign = 0;
                    bi_copy(&stack_vals[stack_top++], &res);
                    bi_free(&a); bi_free(&b); bi_free(&res);
                }
                pc++;
                break;
                
            case OP_DUP:
                if (stack_top < 1) { printf("ERR stack underflow\n"); return; }
                if (stack_top >= STACK_SIZE) { printf("ERR stack underflow\n"); return; }
                bi_copy(&stack_vals[stack_top], &stack_vals[stack_top - 1]);
                stack_top++;
                pc++;
                break;
                
            case OP_SWAP:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                {
                    bigint tmp = stack_vals[stack_top - 1];
                    stack_vals[stack_top - 1] = stack_vals[stack_top - 2];
                    stack_vals[stack_top - 2] = tmp;
                }
                pc++;
                break;
                
            case OP_OVER:
                if (stack_top < 2) { printf("ERR stack underflow\n"); return; }
                if (stack_top >= STACK_SIZE) { printf("ERR stack underflow\n"); return; }
                bi_copy(&stack_vals[stack_top], &stack_vals[stack_top - 2]);
                stack_top++;
                pc++;
                break;
                
            case OP_DROP:
                if (stack_top < 1) { printf("ERR stack underflow\n"); return; }
                bi_free(&stack_vals[--stack_top]);
                pc++;
                break;
                
            case OP_PRINT:
                if (stack_top < 1) { printf("ERR stack underflow\n"); return; }
                {
                    bigint v = stack_vals[--stack_top];
                    bi_print(&v);
                    bi_free(&v);
                }
                pc++;
                break;
                
            case OP_JMP:
                pc = label_pos[ins->label_idx];
                break;
                
            case OP_JZ:
                if (stack_top < 1) { printf("ERR stack underflow\n"); return; }
                {
                    bigint v = stack_vals[--stack_top];
                    int is_zero = (v.sign == 0 || v.len == 0);
                    bi_free(&v);
                    if (is_zero) {
                        pc = label_pos[ins->label_idx];
                    } else {
                        pc++;
                    }
                }
                break;
                
            case OP_CALL:
                if (call_top >= CALL_STACK_SIZE) { printf("ERR call depth\n"); return; }
                call_stack[call_top++] = pc + 1;
                pc = label_pos[ins->label_idx];
                break;
                
            case OP_RET:
                if (call_top <= 0) { printf("ERR return without call\n"); return; }
                pc = call_stack[--call_top];
                break;
                
            case OP_HALT:
                return;
                
            default:
                printf("ERR bad instruction\n");
                return;
        }
    }
}

int main(void) {
    char line[1024];
    
    while (fgets(line, sizeof(line), stdin)) {
        strip_comment(line);
        char *trimmed = trim(line);
        if (*trimmed == '\0') continue;
        
        /* Check if it's a label definition */
        char *colon = strrchr(trimmed, ':');
        if (colon && colon == trimmed + strlen(trimmed) - 1) {
            /* Label definition */
            char name[256];
            size_t name_len = colon - trimmed;
            if (name_len == 0 || name_len >= 256) {
                /* Invalid label name format - but per spec, name is letter/underscore followed by alnum/underscore */
                /* If it doesn't match, it's not a valid label def, treat as instruction? 
                   Per spec: "A line `name:` ... defines a label". So if it ends with ':' and the