#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>
#include <errno.h>

/* Big integer (signed) implementation, base 10^9, little-endian limbs */
#define BASE 1000000000ULL
#define BASE_DIGITS 9

typedef struct {
    int sign;      /* 1 or -1; 0 means zero */
    size_t n;      /* number of limbs */
    size_t cap;
    uint32_t *limbs;
} BigInt;

static void bi_init(BigInt *b) {
    b->sign = 0;
    b->n = 0;
    b->cap = 0;
    b->limbs = NULL;
}

static void bi_free(BigInt *b) {
    free(b->limbs);
    b->limbs = NULL;
    b->n = b->cap = 0;
    b->sign = 0;
}

static void bi_reserve(BigInt *b, size_t cap) {
    if (b->cap >= cap) return;
    size_t newcap = b->cap ? b->cap : 4;
    while (newcap < cap) newcap *= 2;
    uint32_t *p = realloc(b->limbs, newcap * sizeof(uint32_t));
    if (!p) { fprintf(stderr, "ERR\n"); exit(0); }
    b->limbs = p;
    b->cap = newcap;
}

static void bi_trim(BigInt *b) {
    while (b->n > 0 && b->limbs[b->n - 1] == 0) b->n--;
    if (b->n == 0) b->sign = 0;
}

static void bi_set_zero(BigInt *b) {
    b->n = 0;
    b->sign = 0;
}

static void bi_copy(BigInt *dst, const BigInt *src) {
    if (dst == src) return;
    bi_reserve(dst, src->n ? src->n : 1);
    memcpy(dst->limbs, src->limbs, src->n * sizeof(uint32_t));
    dst->n = src->n;
    dst->sign = src->sign;
}

/* compare absolute values: returns -1,0,1 */
static int bi_cmp_abs(const BigInt *a, const BigInt *b) {
    if (a->n != b->n) return a->n < b->n ? -1 : 1;
    for (size_t i = a->n; i-- > 0;) {
        if (a->limbs[i] != b->limbs[i])
            return a->limbs[i] < b->limbs[i] ? -1 : 1;
    }
    return 0;
}

/* compare signed: returns -1,0,1 */
static int bi_cmp(const BigInt *a, const BigInt *b) {
    if (a->sign != b->sign) return a->sign < b->sign ? -1 : 1;
    if (a->sign == 0) return 0;
    int c = bi_cmp_abs(a, b);
    return a->sign > 0 ? c : -c;
}

/* add absolute values: r = |a| + |b|, sign set to +1 */
static void bi_add_abs(BigInt *r, const BigInt *a, const BigInt *b) {
    size_t maxn = a->n > b->n ? a->n : b->n;
    bi_reserve(r, maxn + 1);
    uint64_t carry = 0;
    for (size_t i = 0; i < maxn; i++) {
        uint64_t s = carry;
        if (i < a->n) s += a->limbs[i];
        if (i < b->n) s += b->limbs[i];
        r->limbs[i] = (uint32_t)(s % BASE);
        carry = s / BASE;
    }
    r->n = maxn;
    if (carry) {
        r->limbs[r->n++] = (uint32_t)carry;
    }
    r->sign = 1;
    bi_trim(r);
}

/* subtract absolute values: r = |a| - |b|, requires |a| >= |b| */
static void bi_sub_abs(BigInt *r, const BigInt *a, const BigInt *b) {
    bi_reserve(r, a->n);
    int64_t borrow = 0;
    for (size_t i = 0; i < a->n; i++) {
        int64_t s = (int64_t)a->limbs[i] - borrow - (i < b->n ? (int64_t)b->limbs[i] : 0);
        if (s < 0) { s += (int64_t)BASE; borrow = 1; }
        else borrow = 0;
        r->limbs[i] = (uint32_t)s;
    }
    r->n = a->n;
    r->sign = 1;
    bi_trim(r);
}

/* r = a + b */
static void bi_add(BigInt *r, const BigInt *a, const BigInt *b) {
    if (a->sign == 0) { bi_copy(r, b); return; }
    if (b->sign == 0) { bi_copy(r, a); return; }
    if (a->sign == b->sign) {
        BigInt tmp; bi_init(&tmp);
        bi_add_abs(&tmp, a, b);
        tmp.sign = a->sign;
        bi_copy(r, &tmp);
        bi_free(&tmp);
    } else {
        int c = bi_cmp_abs(a, b);
        if (c == 0) {
            bi_set_zero(r);
        } else if (c > 0) {
            BigInt tmp; bi_init(&tmp);
            bi_sub_abs(&tmp, a, b);
            tmp.sign = a->sign;
            bi_copy(r, &tmp);
            bi_free(&tmp);
        } else {
            BigInt tmp; bi_init(&tmp);
            bi_sub_abs(&tmp, b, a);
            tmp.sign = b->sign;
            bi_copy(r, &tmp);
            bi_free(&tmp);
        }
    }
}

/* parse decimal string (with optional sign) into BigInt */
static void bi_from_str(BigInt *b, const char *s) {
    while (*s && isspace((unsigned char)*s)) s++;
    int sign = 1;
    if (*s == '-') { sign = -1; s++; }
    else if (*s == '+') { s++; }
    while (*s == '0') s++;
    size_t len = 0;
    const char *p = s;
    while (isdigit((unsigned char)*p)) { p++; len++; }
    if (len == 0) { bi_set_zero(b); return; }

    size_t nlimbs = (len + BASE_DIGITS - 1) / BASE_DIGITS;
    bi_reserve(b, nlimbs);
    b->n = nlimbs;
    b->sign = sign;
    /* fill from least significant */
    size_t idx = len;
    for (size_t i = 0; i < nlimbs; i++) {
        size_t start = (idx >= BASE_DIGITS) ? idx - BASE_DIGITS : 0;
        uint32_t v = 0;
        for (size_t j = start; j < idx; j++) {
            v = v * 10 + (uint32_t)(s[j] - '0');
        }
        b->limbs[i] = v;
        idx = start;
    }
    bi_trim(b);
}

/* print BigInt to stdout */
static void bi_print(const BigInt *b) {
    if (b->sign == 0) { putchar('0'); return; }
    if (b->sign < 0) putchar('-');
    printf("%u", b->limbs[b->n - 1]);
    for (size_t i = b->n - 1; i-- > 0;) {
        printf("%09u", b->limbs[i]);
    }
}

int main(void) {
    BigInt sum, prefix, maxprefix, x, tmp;
    bi_init(&sum);
    bi_init(&prefix);
    bi_init(&maxprefix);
    bi_init(&x);
    bi_init(&tmp);
    bi_set_zero(&sum);
    bi_set_zero(&prefix);
    bi_set_zero(&maxprefix);

    char *line = NULL;
    size_t linecap = 0;
    ssize_t len;

    while ((len = getline(&line, &linecap, stdin)) != -1) {
        /* strip whitespace */
        char *start = line;
        while (*start && isspace((unsigned char)*start)) start++;
        char *end = start;
        while (*end && !isspace((unsigned char)*end)) end++;
        if (end == start) continue; /* blank line */

        /* parse into x */
        bi_set_zero(&x);
        bi_from_str(&x, start);

        /* sum += x */
        bi_add(&tmp, &sum, &x);
        bi_copy(&sum, &tmp);

        /* prefix += x */
        bi_add(&tmp, &prefix, &x);
        bi_copy(&prefix, &tmp);

        /* maxprefix = max(maxprefix, prefix) */
        if (bi_cmp(&prefix, &maxprefix) > 0) {
            bi_copy(&maxprefix, &prefix);
        }
    }

    free(line);

    bi_print(&sum);
    putchar('\n');
    bi_print(&maxprefix);
    putchar('\n');

    bi_free(&sum);
    bi_free(&prefix);
    bi_free(&maxprefix);
    bi_free(&x);
    bi_free(&tmp);
    return 0;
}
