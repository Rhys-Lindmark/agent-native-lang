#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <limits.h>

/* Arbitrary precision signed integer using base 10^9 limbs, little-endian. */
typedef struct {
    int sign;      /* 1, -1, or 0 for zero */
    int n;         /* number of limbs used */
    int cap;
    unsigned int *d; /* limbs, each < 10^9 */
} Big;

#define BASE 1000000000u

static void big_init(Big *b) {
    b->sign = 0;
    b->n = 0;
    b->cap = 4;
    b->d = (unsigned int *)malloc(sizeof(unsigned int) * (size_t)b->cap);
}

static void big_free(Big *b) {
    free(b->d);
    b->d = NULL;
    b->n = 0;
    b->cap = 0;
    b->sign = 0;
}

static void big_reserve(Big *b, int cap) {
    if (cap <= b->cap) return;
    int nc = b->cap;
    while (nc < cap) nc *= 2;
    unsigned int *nd = (unsigned int *)realloc(b->d, sizeof(unsigned int) * (size_t)nc);
    b->d = nd;
    b->cap = nc;
}

static void big_trim(Big *b) {
    while (b->n > 0 && b->d[b->n - 1] == 0) b->n--;
    if (b->n == 0) b->sign = 0;
}

static void big_copy(Big *dst, const Big *src) {
    big_reserve(dst, src->n > 0 ? src->n : 1);
    dst->n = src->n;
    dst->sign = src->sign;
    if (src->n > 0) memcpy(dst->d, src->d, sizeof(unsigned int) * (size_t)src->n);
}

/* Compare absolute values: returns -1,0,1 */
static int cmp_abs(const Big *a, const Big *b) {
    if (a->n != b->n) return a->n < b->n ? -1 : 1;
    for (int i = a->n - 1; i >= 0; i--) {
        if (a->d[i] != b->d[i]) return a->d[i] < b->d[i] ? -1 : 1;
    }
    return 0;
}

/* a = a + b, assuming abs addition into result; sign handled separately */
static void add_abs(Big *r, const Big *a, const Big *b) {
    int n = a->n > b->n ? a->n : b->n;
    big_reserve(r, n + 1);
    unsigned long long carry = 0;
    for (int i = 0; i < n; i++) {
        unsigned long long s = carry;
        if (i < a->n) s += a->d[i];
        if (i < b->n) s += b->d[i];
        r->d[i] = (unsigned int)(s % BASE);
        carry = s / BASE;
    }
    r->n = n;
    if (carry) {
        r->d[r->n++] = (unsigned int)carry;
    }
    big_trim(r);
}

/* r = |a| - |b|, requires |a| >= |b| */
static void sub_abs(Big *r, const Big *a, const Big *b) {
    big_reserve(r, a->n);
    long long borrow = 0;
    for (int i = 0; i < a->n; i++) {
        long long s = (long long)a->d[i] - borrow - (i < b->n ? (long long)b->d[i] : 0);
        if (s < 0) { s += BASE; borrow = 1; }
        else borrow = 0;
        r->d[i] = (unsigned int)s;
    }
    r->n = a->n;
    big_trim(r);
}

/* r = a + b (signed) */
static void big_add(Big *r, const Big *a, const Big *b) {
    if (a->sign == 0) { big_copy(r, b); return; }
    if (b->sign == 0) { big_copy(r, a); return; }
    if (a->sign == b->sign) {
        add_abs(r, a, b);
        r->sign = a->sign;
    } else {
        int c = cmp_abs(a, b);
        if (c == 0) {
            r->n = 0; r->sign = 0;
        } else if (c > 0) {
            sub_abs(r, a, b);
            r->sign = a->sign;
        } else {
            sub_abs(r, b, a);
            r->sign = b->sign;
        }
    }
}

/* Set Big from string of digits with optional leading '-' */
static void big_from_str(Big *b, const char *s) {
    int neg = 0;
    if (*s == '-') { neg = 1; s++; }
    else if (*s == '+') { s++; }
    while (*s == '0' && s[1]) s++;
    int len = (int)strlen(s);
    if (len == 0) { b->n = 0; b->sign = 0; return; }
    int limbs = (len + 8) / 9;
    big_reserve(b, limbs);
    b->n = 0;
    int end = len;
    while (end > 0) {
        int start = end - 9;
        if (start < 0) start = 0;
        unsigned int v = 0;
        for (int i = start; i < end; i++) v = v * 10 + (unsigned int)(s[i] - '0');
        b->d[b->n++] = v;
        end = start;
    }
    b->sign = (b->n == 0) ? 0 : (neg ? -1 : 1);
    big_trim(b);
}

static void big_print(const Big *b) {
    if (b->sign == 0 || b->n == 0) { putchar('0'); return; }
    if (b->sign < 0) putchar('-');
    printf("%u", b->d[b->n - 1]);
    for (int i = b->n - 2; i >= 0; i--) printf("%09u", b->d[i]);
}

/* Parse a line: returns 1 if integer found, 0 if blank/invalid */
static int parse_line(const char *line, Big *out) {
    const char *p = line;
    while (*p && isspace((unsigned char)*p)) p++;
    if (*p == '\0') return 0;
    int neg = 0;
    if (*p == '-' || *p == '+') { neg = (*p == '-'); p++; }
    if (!isdigit((unsigned char)*p)) return 0;
    /* Build digit string */
    char buf[64];
    int len = 0;
    while (isdigit((unsigned char)*p)) {
        if (len < 63) buf[len++] = *p;
        p++;
    }
    buf[len] = '\0';
    while (*p && isspace((unsigned char)*p)) p++;
    if (*p != '\0') return 0;
    if (neg) {
        /* prepend '-' */
        char tmp[65];
        tmp[0] = '-';
        memcpy(tmp + 1, buf, (size_t)len + 1);
        big_from_str(out, tmp);
    } else {
        big_from_str(out, buf);
    }
    return 1;
}

int main(void) {
    Big sum, maxpref, cur, x, tmp;
    big_init(&sum);
    big_init(&maxpref);
    big_init(&cur);
    big_init(&x);
    big_init(&tmp);

    char *line = NULL;
    size_t cap = 0;
    ssize_t got;

    while ((got = getline(&line, &cap, stdin)) != -1) {
        if (parse_line(line, &x)) {
            /* sum += x */
            big_add(&tmp, &sum, &x);
            big_copy(&sum, &tmp);
            /* cur += x */
            big_add(&tmp, &cur, &x);
            big_copy(&cur, &tmp);
            /* maxpref = max(maxpref, cur) */
            if (cur.sign > 0 && (maxpref.sign < 0 || cmp_abs(&cur, &maxpref) > 0)) {
                big_copy(&maxpref, &cur);
            }
        }
    }

    big_print(&sum);
    putchar('\n');
    big_print(&maxpref);
    putchar('\n');

    free(line);
    big_free(&sum);
    big_free(&maxpref);
    big_free(&cur);
    big_free(&x);
    big_free(&tmp);
    return 0;
}
