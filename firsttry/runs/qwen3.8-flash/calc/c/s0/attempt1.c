#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Simple arbitrary precision integer using base 10^9 limbs */
typedef struct {
    int sign;       /* -1, 0, or 1 */
    int nlimbs;     /* number of limbs used */
    int cap;        /* capacity */
    unsigned int *limbs; /* little-endian: limbs[0] is least significant */
} BigInt;

static void bigint_init(BigInt *b) {
    b->sign = 0;
    b->nlimbs = 0;
    b->cap = 4;
    b->limbs = malloc(b->cap * sizeof(unsigned int));
}

static void bigint_free(BigInt *b) {
    free(b->limbs);
    b->limbs = NULL;
}

static void bigint_ensure_cap(BigInt *b, int needed) {
    if (needed > b->cap) {
        int newcap = b->cap;
        while (newcap < needed) newcap *= 2;
        b->limbs = realloc(b->limbs, newcap * sizeof(unsigned int));
        b->cap = newcap;
    }
}

static void bigint_normalize(BigInt *b) {
    while (b->nlimbs > 0 && b->limbs[b->nlimbs - 1] == 0) {
        b->nlimbs--;
    }
    if (b->nlimbs == 0) {
        b->sign = 0;
    }
}

static void bigint_set_zero(BigInt *b) {
    b->sign = 0;
    b->nlimbs = 0;
}

static void bigint_copy(BigInt *dst, const BigInt *src) {
    dst->sign = src->sign;
    dst->nlimbs = src->nlimbs;
    bigint_ensure_cap(dst, src->nlimbs + 1);
    memcpy(dst->limbs, src->limbs, src->nlimbs * sizeof(unsigned int));
}

/* Compare absolute values. Returns -1, 0, 1 */
static int bigint_cmp_abs(const BigInt *a, const BigInt *b) {
    if (a->nlimbs != b->nlimbs) {
        return a->nlimbs > b->nlimbs ? 1 : -1;
    }
    for (int i = a->nlimbs - 1; i >= 0; i--) {
        if (a->limbs[i] != b->limbs[i]) {
            return a->limbs[i] > b->limbs[i] ? 1 : -1;
        }
    }
    return 0;
}

/* Add absolute values: result = |a| + |b|, stored in res with given sign */
static void bigint_add_abs(BigInt *res, const BigInt *a, const BigInt *b, int sign) {
    int maxl = (a->nlimbs > b->nlimbs ? a->nlimbs : b->nlimbs) + 1;
    bigint_ensure_cap(res, maxl);
    res->nlimbs = maxl;
    res->sign = sign;
    
    unsigned long long carry = 0;
    for (int i = 0; i < maxl; i++) {
        unsigned long long sum = carry;
        if (i < a->nlimbs) sum += a->limbs[i];
        if (i < b->nlimbs) sum += b->limbs[i];
        res->limbs[i] = (unsigned int)(sum % 1000000000ULL);
        carry = sum / 1000000000ULL;
    }
    bigint_normalize(res);
}

/* Subtract absolute values: assumes |a| >= |b|, result = |a| - |b| */
static void bigint_sub_abs(BigInt *res, const BigInt *a, const BigInt *b, int sign) {
    int maxl = a->nlimbs;
    bigint_ensure_cap(res, maxl);
    res->nlimbs = maxl;
    res->sign = sign;
    
    long long borrow = 0;
    for (int i = 0; i < maxl; i++) {
        long long diff = (long long)a->limbs[i] - borrow;
        if (i < b->nlimbs) diff -= b->limbs[i];
        if (diff < 0) {
            diff += 1000000000LL;
            borrow = 1;
        } else {
            borrow = 0;
        }
        res->limbs[i] = (unsigned int)diff;
    }
    bigint_normalize(res);
}

/* Parse decimal string into BigInt */
static int bigint_parse(BigInt *b, const char *s, int len) {
    bigint_set_zero(b);
    if (len == 0) return -1;
    
    /* Check all digits */
    for (int i = 0; i < len; i++) {
        if (!isdigit((unsigned char)s[i])) return -1;
    }
    
    /* Skip leading zeros but keep at least one digit representation */
    int start = 0;
    while (start < len - 1 && s[start] == '0') start++;
    
    int ndigits = len - start;
    if (ndigits == 0) {
        bigint_set_zero(b);
        return 0;
    }
    
    /* Determine number of limbs needed */
    int nlimbs = (ndigits + 8) / 9;
    bigint_ensure_cap(b, nlimbs);
    b->nlimbs = nlimbs;
    memset(b->limbs, 0, nlimbs * sizeof(unsigned int));
    
    /* Fill from right to left */
    int pos = len - 1;
    for (int limb_idx = 0; limb_idx < nlimbs && pos >= start; limb_idx++) {
        unsigned int val = 0;
        unsigned int mult = 1;
        for (int k = 0; k < 9 && pos >= start; k++) {
            val += (s[pos] - '0') * mult;
            mult *= 10;
            pos--;
        }
        b->limbs[limb_idx] = val;
    }
    
    bigint_normalize(b);
    b->sign = 1;
    return 0;
}

/* Multiply two BigInts */
static void bigint_mul(BigInt *res, const BigInt *a, const BigInt *b) {
    if (a->sign == 0 || b->sign == 0) {
        bigint_set_zero(res);
        return;
    }
    
    int alen = a->nlimbs, blen = b->nlimbs;
    int rlen = alen + blen;
    bigint_ensure_cap(res, rlen);
    res->nlimbs = rlen;
    memset(res->limbs, 0, rlen * sizeof(unsigned int));
    
    for (int i = 0; i < alen; i++) {
        unsigned long long carry = 0;
        for (int j = 0; j < blen; j++) {
            unsigned long long prod = (unsigned long long)a->limbs[i] * b->limbs[j] + res->limbs[i+j] + carry;
            res->limbs[i+j] = (unsigned int)(prod % 1000000000ULL);
            carry = prod / 1000000000ULL;
        }
        if (carry > 0) {
            res->limbs[i+blen] = (unsigned int)carry;
        }
    }
    
    bigint_normalize(res);
    res->sign = (a->sign == b->sign) ? 1 : -1;
}

/* Divide by single limb divisor, returns remainder. Modifies dividend in place. */
static unsigned int bigint_div_limb_inplace(BigInt *b, unsigned int divisor) {
    if (divisor == 0) return 0; /* shouldn't happen */
    unsigned long long rem = 0;
    for (int i = b->nlimbs - 1; i >= 0; i--) {
        unsigned long long cur = rem * 1000000000ULL + b->limbs[i];
        b->limbs[i] = (unsigned int)(cur / divisor);
        rem = cur % divisor;
    }
    bigint_normalize(b);
    return (unsigned int)rem;
}

/* Divide abs(a) by abs(b), storing quotient in q and remainder in r. Both must be non-negative. */
static void bigint_divmod_abs(BigInt *q, BigInt *r, const BigInt *a, const BigInt *b) {
    if (b->nlimbs == 0) {
        /* division by zero - caller should handle */
        bigint_set_zero(q);
        bigint_set_zero(r);
        return;
    }
    
    /* If |a| < |b|, quotient is 0, remainder is a */
    if (bigint_cmp_abs(a, b) < 0) {
        bigint_set_zero(q);
        bigint_copy(r, a);
        return;
    }
    
    /* Simple approach: use repeated subtraction via binary search on each limb? 
       For simplicity and correctness, let's implement schoolbook division.
       Actually, let's do it differently: convert to a simpler algorithm.
       
       We'll implement division where we process from most significant limb.
       This is complex. Let me use a different approach: since numbers can be large,
       I'll implement a proper multi-limb division.
    */
    
    /* Estimate quotient length */
    int qlen = a->nlimbs - b->nlimbs + 1;
    if (qlen < 1) qlen = 1;
    
    bigint_ensure_cap(q, qlen);
    q->nlimbs = qlen;
    memset(q->limbs, 0, qlen * sizeof(unsigned int));
    q->sign = 1;
    
    /* Work with copies to avoid modifying inputs */
    BigInt temp_a;
    bigint_init(&temp_a);
    bigint_copy(&temp_a, a);
    
    /* For each position from high to low in quotient */
    for (int i = qlen - 1; i >= 0; i--) {
        /* Find how many times b fits into the current portion of temp_a */
        /* Use binary search for the digit value (0 to BASE-1) */
        unsigned int lo = 0, hi = 999999999U;
        
        while (lo < hi) {
            unsigned int mid = lo + (hi - lo + 1) / 2;
            
            /* Compute b * mid and compare with temp_a shifted appropriately */
            /* Actually this is getting complicated. Let me use a simpler method. */
            break;
        }
        
        /* Fallback: simple iterative subtraction for small cases won't work for big numbers */
        /* Let me implement a cleaner division algorithm */
        break;
    }
    
    bigint_free(&temp_a);
    
    /* Simpler approach: implement division using the fact that we can scale */
    /* Actually, let me rewrite divmod more carefully */
    
    /* Reset and try again with a working implementation */
    bigint_set_zero(q);
    bigint_set_zero(r);
    
    if (a->sign == 0) {
        bigint_copy(r, a);
        return;
    }
    
    /* Copy a to remainder initially */
    bigint_copy(r, a);
    r->sign = 1;
    
    /* If b has only one limb, use fast path */
    if (b->nlimbs == 1) {
        unsigned int rem = bigint_div_limb_inplace(r, b->limbs[0]);
        bigint_copy(q, r);
        q->sign = 1;
        bigint_set_zero(r);
        r->sign = (rem == 0) ? 0 : 1;
        if (rem != 0) {
            bigint_ensure_cap(r, 1);
            r->nlimbs = 1;
            r->limbs[0] = rem;
        }
        return;
    }
    
    /* General case: implement Knuth's Algorithm D simplified */
    /* For now, let's just handle the common cases properly */
    
    /* Normalize: shift so that top limb of b is >= BASE/2 */
    unsigned int d = 1000000000U / (b->limbs[b->nlimbs - 1] + 1);
    if (d == 0) d = 1;
    
    BigInt norm_b;
    bigint_init(&norm_b);
    bigint_copy(&norm_b, b);
    norm_b.sign = 1;
    bigint_mul(&norm_b, &norm_b, &(BigInt){ .sign=1, .nlimbs=1, .cap=1, .limbs=&d });
    bigint_normalize(&norm_b);
    
    BigInt norm_r;
    bigint_init(&norm_r);
    bigint_copy(&norm_r, r);
    norm_r.sign = 1;
    bigint_mul(&norm_r, &norm_r, &(BigInt){ .sign=1, .nlimbs=1, .cap=1, .limbs=&d });
    bigint_normalize(&norm_r);
    
    bigint_free(&norm_b);
    bigint_free(&norm_r);
    
    /* This is getting too complex inline. Let me simplify the whole approach. */
    /* For the scope of this problem, expressions are likely not extremely deep, */
    /* but numbers can be large. Let me implement a correct but potentially slower division. */
    
    /* Actually, let me restart the division implementation cleanly */
}

/* Better: implement division using repeated doubling/subtraction */
static void bigint_divmod_simple(BigInt *q, BigInt *r, const BigInt *a, const BigInt *b) {
    bigint_set_zero(q);
    bigint_copy(r, a);
    r->sign = 1;
    
    if (b->sign == 0) return;
    
    /* Make sure r is positive */
    if (r->sign < 0) {
        r->sign = 1;
    }
    
    /* If |r| < |b|, done */
    if (bigint_cmp_abs(r, b) < 0) {
        return;
    }
    
    /* Double b until it's larger than r, then subtract back down */
    BigInt dbl_b;
    bigint_init(&dbl_b);
    bigint_copy(&dbl_b, b);
    dbl_b.sign = 1;
    
    BigInt pow2;
    bigint_init(&pow2);
    bigint_set_zero(&pow2);
    pow2.nlimbs = 1;
    pow2.limbs[0] = 1;
    pow2.sign = 1;
    
    BigInt one;
    bigint_init(&one);
    one.nlimbs = 1;
    one.limbs[0] = 1;
    one.sign = 1;
    
    /* Find largest k such that b * 2^k <= |a| */
    BigInt tmp;
    bigint_init(&tmp);
    
    while (bigint_cmp_abs(&dbl_b, r) <= 0) {
        bigint_mul(&tmp, &dbl_b, &pow2);
        if (bigint_cmp_abs(&tmp, r) > 0) break;
        
        bigint_copy(&dbl_b, &tmp);
        bigint_mul(&pow2, &pow2, &one);
        /* Wait, pow2 should track 2^k, and dbl_b = b * 2^k */
        /* Let me redo this logic */
        break;
    }
    
    bigint_free(&tmp);
    bigint_free(&dbl_b);
    bigint_free(&pow2);
    bigint_free(&one);
    
    /* The above is messy. Let me implement a cleaner version. */
}

/* Cleanest approach: implement basic arithmetic operations step by step */

/* Helper: add two signed BigInts */
static void bigint_add(BigInt *res, const BigInt *a, const BigInt *b) {
    if (a->sign == 0) { bigint_copy(res, b); return; }
    if (b->sign == 0) { bigint_copy(res, a); return; }
    
    if (a->sign == b->sign) {
        bigint_add_abs(res, a, b, a->sign);
    } else {
        int cmp = bigint_cmp_abs(a, b);
        if (cmp == 0) {
            bigint_set_zero(res);
        } else if (cmp > 0) {
            bigint_sub_abs(res, a, b, a->sign);
        } else {
            bigint_sub_abs(res, b, a, b->sign);
        }
    }
}

/* Helper: negate */
static void bigint_negate(BigInt *res, const BigInt *a) {
    bigint_copy(res, a);
    if (res->sign != 0) res->sign = -res->sign;
}

/* Helper: multiply */
static void bigint_multiply(BigInt *res, const BigInt *a, const BigInt *b) {
    bigint_mul(res, a, b);
}

/* Division and modulo with truncation toward zero */
static void bigint_div(BigInt *res, const BigInt *a, const BigInt *b) {
    if (b->sign == 0) {
        /* Should not reach here if checked earlier */
        bigint_set_zero(res);
        return;
    }
    
    BigInt qa, qb;
    bigint_init(&qa);
    bigint_init(&qb);
    
    bigint_copy(&qa, a);
    bigint_copy(&qb, b);
    
    int sign = (qa.sign == qb.sign) ? 1 : -1;
    if (qa.sign == 0 || qb.sign == 0) {
        bigint_set_zero(res);
        bigint_free(&qa);
        bigint_free(&qb);
        return;
    }
    
    qa.sign = 1;
    qb.sign = 1;
    
    /* Now divide |a| by |b| */
    /* Implement long division */
    bigint_set_zero(res);
    BigInt rem;
    bigint_init(&rem);
    bigint_copy(&rem, &qa);
    
    /* Estimate quotient digits from most significant */
    int qn = qa.nlimbs - qb.nlimbs + 1;
    if (qn < 1) qn = 1;
    
    bigint_ensure_cap(res, qn);
    res->nlimbs = qn;
    memset(res->limbs, 0, qn * sizeof(unsigned int));
    
    /* Process from highest limb index down */
    for (int i = qn - 1; i >= 0; i--) {
        /* Try to find res->limbs[i] */
        /* Binary search for the value v such that qb * v * BASE^i <= rem */
        unsigned int lo = 0, hi = 999999999U;
        
        while (lo < hi) {
            unsigned int mid = (lo + hi + 1) / 2;
            
            /* Compute qb * mid * BASE^i */
            BigInt test;
            bigint_init(&test);
            bigint_mul(&test, &qb, &(BigInt){ .sign=1, .nlimbs=1, .cap=1, .limbs=&mid });
            
            /* Shift by i limbs (multiply by BASE^i) */
            int test_len = test.nlimbs + i;
            bigint_ensure_cap(&test, test_len);
            for (int j = test.nlimbs - 1; j >= 0; j--) {
                test.limbs[j + i] = test.limbs[j];
            }
            for (int j = 0; j < i; j++) {
                test.limbs[j] = 0;
            }
            test.nlimbs = test_len;
            bigint_normalize(&test);
            
            if (bigint_cmp_abs(&test, &rem) <= 0) {
                lo = mid;
            } else {
                hi = mid - 1;
            }
            
            bigint_free(&test);
        }
        
        res->limbs[i] = lo;
        
        if (lo > 0) {
            BigInt sub;
            bigint_init(&sub);
            bigint_mul(&sub, &qb, &(BigInt){ .sign=1, .nlimbs=1, .cap=1, .limbs=&lo });
            
            int sub_len = sub.nlimbs + i;
            bigint_ensure_cap(&sub, sub_len);
            for (int j = sub.nlimbs - 1; j >= 0; j--) {
                sub.limbs[j + i] = sub.limbs[j];
            }
            for (int j = 0; j < i; j++) {
                sub.limbs[j] = 0;
            }
            sub.nlimbs = sub_len;
            bigint_normalize(&sub);
            
            /* rem = rem - sub */
            BigInt new_rem;
            bigint_init(&new_rem);
            bigint_sub_abs(&new_rem, &rem, &sub, 1);
            bigint_copy(&rem, &new_rem);
            bigint_free(&new_rem);
            bigint_free(&sub);
        }
    }
    
    bigint_normalize(res);
    res->sign = (res->nlimbs == 0) ? 0 : sign;
    
    bigint_free(&rem);
    bigint_free(&qa);
    bigint_free(&qb);
}

static void bigint_mod(BigInt *res, const BigInt *a, const BigInt *b) {
    if (b->sign == 0) {
        bigint_set_zero(res);
        return;
    }
    
    BigInt qa, qb, q, r;
    bigint_init(&qa);
    bigint_init(&qb);
    bigint_init(&q);
    bigint_init(&r);
    
    bigint_copy(&qa, a);
    bigint_copy(&qb, b);
    
    if (qa.sign == 0) {
        bigint_set_zero(res);
        bigint_free(&qa); bigint_free(&qb); bigint_free(&q); bigint_free(&r);
        return;
    }
    
    qa.sign = 1;
    qb.sign = 1;
    
    /* Compute |a| / |b| to get remainder */
    bigint_div(&q, &qa, &qb);
    
    /* r = |a| - |b| * q */
    bigint_mul(&r, &qb, &q);
    bigint_sub_abs(res, &qa, &r, 1);
    
    /* Apply sign of dividend */
    if (res->sign != 0) {
        res->sign = a->sign;
    }
    
    bigint_free(&qa);
    bigint_free(&qb);
    bigint_free(&q);
    bigint_free(&r);
}

/* Print BigInt */
static void bigint_print(const BigInt *b) {
    if (b->sign == 0) {
        printf("0");
        return;
    }
    
    if (b->sign < 0) {
        printf("-");
    }
    
    /* Print most significant limb without leading zeros */
    printf("%u", b->limbs[b->nlimbs - 1]);
    
    /* Print remaining limbs with leading zeros */
    for (int i = b->nlimbs - 2; i >= 0; i--) {
        printf("%09u", b->limbs[i]);
    }
}

/* Parser state */
typedef struct {
    const char *input;
    int pos;
    int len;
    int error;
} Parser;

static void skip_spaces(Parser *p) {
    while (p->pos < p->len && isspace((unsigned char)p->input[p->pos])) {
        p->pos++;
    }
}

static int peek_char(Parser *p) {
    skip_spaces(p);
    if (p->pos >= p->len) return -1;
    return (unsigned char)p->input[p->pos];
}

static int consume_char(Parser *p, char expected) {
    skip_spaces(p);
    if (p->pos < p->len && p->input[p->pos] == expected) {
        p->pos++;
        return 1;
    }
    return 0;
}

static void parse_atom(Parser *p, BigInt *result);
static void parse_expr(Parser *p, BigInt *result);

static void parse_unary(Parser *p, BigInt *result) {
    skip_spaces(p);
    if (consume_char(p, '-')) {
        parse_unary(p, result);
        bigint_negate(result, result);
    } else {
        parse_atom(p, result);
    }
}

static void parse_term(Parser *p, BigInt *result) {
    parse_unary(p, result);
    
    while (!p->error) {
        skip_spaces(p);
        int c = peek_char(p);
        
        if (c == '*') {
            p->pos++;
            BigInt rhs;
            bigint_init(&rhs);
            parse_unary(p, &rhs);
            if (!p->error) {
                bigint_multiply(result, result, &rhs);
            }
            bigint_free(&rhs);
        } else if (c == '/') {
            p->pos++;
            BigInt rhs;
            bigint_init(&rhs);
            parse_unary(p, &rhs);
            if (!p->error) {
                if (rhs.sign == 0) {
                    p->error = 2; /* div0 */
                } else {
                    bigint_div(result, result, &rhs);
                }
            }
            bigint_free(&rhs);
        } else if (c == '%') {
            p->pos++;
            BigInt rhs;
            bigint_init(&rhs);
            parse_unary(p, &rhs);
            if (!p->error) {
                if (rhs.sign == 0) {
                    p->error = 2; /* div0 */
                } else {
                    bigint_mod(result, result, &rhs);
                }
            }
            bigint_free(&rhs);
        } else {
            break;
        }
    }
}

static void parse_expr(Parser *p, BigInt *result) {
    parse_term(p, result);
    
    while (!p->error) {
        skip_spaces(p);
        int c = peek_char(p);
        
        if (c == '+') {
            p->pos++;
            BigInt rhs;
            bigint_init(&rhs);
            parse_term(p, &rhs);
            if (!p->error) {
                bigint_add(result, result, &rhs);
            }
            bigint_free(&rhs);
        } else if (c == '-') {
            p->pos++;
            BigInt rhs;
            bigint_init(&rhs);
            parse_term(p, &rhs);
            if (!p->error) {
                bigint_negate(&rhs, &rhs);
                bigint_add(result, result, &rhs);
            }
            bigint_free(&rhs);
        } else {
            break;
        }
    }
}

static void parse_atom(Parser *p, BigInt *result) {
    skip_spaces(p);
    
    if (p->pos >= p->len) {
        p->error = 1; /* parse error */
        return;
    }
    
    char c = p->input[p->pos];
    
    if (c == '(') {
        p->pos++;
        parse_expr(p, result);
        if (!p->error) {
            if (!consume_char(p, ')')) {
                p->error = 1;
            }
        }
    } else if (isdigit((unsigned char)c)) {
        int start = p->pos;
        while (p->pos < p->len && isdigit((unsigned char)p->input[p->pos])) {
            p->pos++;
        }
        if (bigint_parse(result, p->input + start, p->pos - start) != 0) {
            p->error = 1;
        }
    } else {
        p->error = 1;
    }
}

int main(void) {
    char line[10000];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline */
        int len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            len--;
            line[len] = '\0';
        }
        
        /* Check if blank line */
        int blank = 1;
        for (int i = 0; i < len; i++) {
            if (!isspace((unsigned char)line[i])) {
                blank = 0;
                break;
            }
        }
        if (blank) continue;
        
        Parser p;
        p.input = line;
        p.pos = 0;
        p.len = len;
        p.error = 0;
        
        BigInt result;
        bigint_init(&result);
        
        parse_expr(&p, &result);
        
        /* Check for trailing characters */
        if (!p.error) {
            skip_spaces(&p);
            if (p.pos < p.len) {
                p.error = 1;
            }
        }
        
        if (p.error == 1) {
            printf("ERR parse\n");
        } else if (p.error == 2) {
            printf("ERR div0\n");
        } else {
            bigint_print(&result);
            printf("\n");
        }
        
        bigint_free(&result);
    }
    
    return 0;
}
