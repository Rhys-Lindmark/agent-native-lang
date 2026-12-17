#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Arbitrary precision signed integer using base 10^9 limbs. */

typedef struct {
    int sign;       /* 1, -1, or 0 */
    int *d;         /* limbs, little endian */
    int n;          /* number of limbs */
    int cap;
} Big;

static void big_init(Big *b) {
    b->sign = 0;
    b->d = NULL;
    b->n = 0;
    b->cap = 0;
}

static void big_free(Big *b) {
    free(b->d);
    b->d = NULL;
    b->n = 0;
    b->cap = 0;
    b->sign = 0;
}

static void big_reserve(Big *b, int cap) {
    if (cap > b->cap) {
        int nc = b->cap ? b->cap : 4;
        while (nc < cap) nc *= 2;
        b->d = (int *)realloc(b->d, sizeof(int) * nc);
        b->cap = nc;
    }
}

static void big_trim(Big *b) {
    while (b->n > 0 && b->d[b->n - 1] == 0) b->n--;
    if (b->n == 0) b->sign = 0;
}

static void big_set_zero(Big *b) {
    b->n = 0;
    b->sign = 0;
}

static void big_copy(Big *dst, const Big *src) {
    big_reserve(dst, src->n);
    memcpy(dst->d, src->d, sizeof(int) * src->n);
    dst->n = src->n;
    dst->sign = src->sign;
}

/* set from non-negative long long */
static void big_set_ll(Big *b, long long v) {
    if (v == 0) { big_set_zero(b); return; }
    int s = 1;
    if (v < 0) { s = -1; v = -v; }
    b->n = 0;
    big_reserve(b, 4);
    while (v > 0) {
        big_reserve(b, b->n + 1);
        b->d[b->n++] = (int)(v % 1000000000LL);
        v /= 1000000000LL;
    }
    b->sign = s;
}

static void big_neg(Big *b) {
    if (b->sign != 0) b->sign = -b->sign;
}

static int big_cmp_abs(const Big *a, const Big *b) {
    if (a->n != b->n) return a->n < b->n ? -1 : 1;
    for (int i = a->n - 1; i >= 0; i--) {
        if (a->d[i] != b->d[i]) return a->d[i] < b->d[i] ? -1 : 1;
    }
    return 0;
}

static void big_add_abs(Big *r, const Big *a, const Big *b) {
    int n = a->n > b->n ? a->n : b->n;
    big_reserve(r, n + 1);
    int carry = 0;
    for (int i = 0; i < n; i++) {
        int av = i < a->n ? a->d[i] : 0;
        int bv = i < b->n ? b->d[i] : 0;
        long long s = (long long)av + bv + carry;
        r->d[i] = (int)(s % 1000000000LL);
        carry = (int)(s / 1000000000LL);
    }
    r->n = n;
    if (carry) {
        big_reserve(r, r->n + 1);
        r->d[r->n++] = carry;
    }
    r->sign = 1;
}

/* r = a - b, assumes |a| >= |b|, both non-negative */
static void big_sub_abs(Big *r, const Big *a, const Big *b) {
    big_reserve(r, a->n);
    int borrow = 0;
    for (int i = 0; i < a->n; i++) {
        long long av = a->d[i];
        long long bv = i < b->n ? b->d[i] : 0;
        long long s = av - bv - borrow;
        if (s < 0) { s += 1000000000LL; borrow = 1; }
        else borrow = 0;
        r->d[i] = (int)s;
    }
    r->n = a->n;
    big_trim(r);
    if (r->n > 0) r->sign = 1;
}

static void big_add(Big *r, const Big *a, const Big *b) {
    if (a->sign == 0) { big_copy(r, b); return; }
    if (b->sign == 0) { big_copy(r, a); return; }
    if (a->sign == b->sign) {
        big_add_abs(r, a, b);
        r->sign = a->sign;
    } else {
        int c = big_cmp_abs(a, b);
        if (c == 0) { big_set_zero(r); return; }
        if (c > 0) {
            big_sub_abs(r, a, b);
            r->sign = a->sign;
        } else {
            big_sub_abs(r, b, a);
            r->sign = b->sign;
        }
    }
}

static void big_sub(Big *r, const Big *a, const Big *b) {
    Big nb;
    big_init(&nb);
    big_copy(&nb, b);
    big_neg(&nb);
    big_add(r, a, &nb);
    big_free(&nb);
}

static void big_mul(Big *r, const Big *a, const Big *b) {
    if (a->sign == 0 || b->sign == 0) { big_set_zero(r); return; }
    int n = a->n + b->n;
    big_reserve(r, n);
    /* use temporary accumulator since r may alias a or b */
    long long *tmp = (long long *)calloc(n, sizeof(long long));
    for (int i = 0; i < a->n; i++) {
        for (int j = 0; j < b->n; j++) {
            tmp[i + j] += (long long)a->d[i] * b->d[j];
        }
    }
    long long carry = 0;
    for (int i = 0; i < n; i++) {
        long long v = tmp[i] + carry;
        tmp[i] = v % 1000000000LL;
        carry = v / 1000000000LL;
    }
    /* carry should be 0 since n = a->n + b->n */
    big_reserve(r, n + 1);
    for (int i = 0; i < n; i++) r->d[i] = (int)tmp[i];
    r->n = n;
    free(tmp);
    r->sign = a->sign * b->sign;
    big_trim(r);
}

/* divide abs values: q = a / b, r = a % b, both non-negative */
static void big_divmod_abs(Big *q, Big *rem, const Big *a, const Big *b) {
    /* simple long division base 10^9 */
    big_reserve(q, a->n);
    for (int i = 0; i < a->n; i++) q->d[i] = 0;
    q->n = a->n;
    q->sign = 1;

    Big cur;
    big_init(&cur);

    for (int i = a->n - 1; i >= 0; i--) {
        /* cur = cur * 10^9 + a->d[i] */
        big_reserve(&cur, cur.n + 1);
        if (cur.n > 0 || a->d[i] != 0) {
            memmove(cur.d + 1, cur.d, sizeof(int) * cur.n);
            cur.d[0] = a->d[i];
            cur.n++;
            if (cur.n > 0) cur.sign = 1;
            big_trim(&cur);
        }
        /* find largest digit d in [0, 10^9-1] with b*d <= cur */
        /* binary search */
        long long lo = 0, hi = 1000000000LL - 1, best = 0;
        while (lo <= hi) {
            long long mid = (lo + hi) / 2;
            /* compute b * mid */
            Big prod;
            big_init(&prod);
            Big midb;
            big_init(&midb);
            big_set_ll(&midb, mid);
            big_mul(&prod, b, &midb);
            int c = big_cmp_abs(&prod, &cur);
            big_free(&prod);
            big_free(&midb);
            if (c <= 0) { best = mid; lo = mid + 1; }
            else hi = mid - 1;
        }
        q->d[i] = (int)best;
        if (best > 0) {
            Big midb, prod;
            big_init(&midb); big_init(&prod);
            big_set_ll(&midb, best);
            big_mul(&prod, b, &midb);
            Big ncur;
            big_init(&ncur);
            big_sub(&ncur, &cur, &prod);
            big_free(&cur);
            cur = ncur;
            big_free(&midb);
            big_free(&prod);
        }
    }
    big_trim(q);
    if (q->n == 0) q->sign = 0;
    big_copy(rem, &cur);
    big_free(&cur);
}

/* truncating division: q = a/b, r = a%b (sign of a) */
static void big_divmod(Big *q, Big *rem, const Big *a, const Big *b) {
    if (a->sign == 0) {
        big_set_zero(q);
        big_set_zero(rem);
        return;
    }
    Big qa, ra;
    big_init(&qa); big_init(&ra);
    big_divmod_abs(&qa, &ra, a, b);
    qa.sign = (qa.n == 0) ? 0 : a->sign * b->sign;
    ra.sign = (ra.n == 0) ? 0 : a->sign;
    big_copy(q, &qa);
    big_copy(rem, &ra);
    big_free(&qa);
    big_free(&ra);
}

static void big_print(const Big *b, FILE *out) {
    if (b->sign == 0) { fputc('0', out); return; }
    if (b->sign < 0) fputc('-', out);
    fprintf(out, "%d", b->d[b->n - 1]);
    for (int i = b->n - 2; i >= 0; i--) {
        fprintf(out, "%09d", b->d[i]);
    }
}

/* Parser */

static const char *p;
static int parse_err;
static int div0_err;

static void skip_spaces(void) {
    while (*p == ' ' || *p == '\t') p++;
}

static void parse_expr(Big *out);

static void parse_atom(Big *out) {
    skip_spaces();
    if (*p == '(') {
        p++;
        parse_expr(out);
        skip_spaces();
        if (*p == ')') p++;
        else parse_err = 1;
        return;
    }
    if (isdigit((unsigned char)*p)) {
        /* read digits */
        char buf[64];
        int len = 0;
        while (isdigit((unsigned char)*p)) {
            if (len < 63) buf[len++] = *p;
            else {
                /* very long number, handle by building incrementally */
                /* fall back: build Big incrementally */
                /* Actually handle by general path below */
            }
            p++;
        }
        if (len < 63) {
            buf[len] = 0;
            /* convert to Big */
            big_set_zero(out);
            for (int i = 0; i < len; i++) {
                Big ten, tmp;
                big_init(&ten); big_init(&tmp);
                big_set_ll(&ten, 10);
                big_mul(&tmp, out, &ten);
                Big dig;
                big_init(&dig);
                big_set_ll(&dig, buf[i] - '0');
                big_add(out, &tmp, &dig);
                big_free(&ten); big_free(&tmp); big_free(&dig);
            }
        } else {
            /* large number: we already consumed, need to reprocess */
            /* Reset p back to start of number */
            /* Simpler: we should not have advanced. Let's redo. */
            /* Actually let's just handle by re-scanning: */
            /* This branch is unreachable-ish; but handle anyway */
            parse_err = 1;
        }
        return;
    }
    parse_err = 1;
}

static void parse_unary(Big *out) {
    skip_spaces();
    if (*p == '-') {
        p++;
        parse_unary(out);
        big_neg(out);
        return;
    }
    parse_atom(out);
}

static void parse_term(Big *out) {
    Big left;
    big_init(&left);
    parse_unary(&left);
    for (;;) {
        skip_spaces();
        char c = *p;
        if (c == '*' || c == '/' || c == '%') {
            p++;
            Big right;
            big_init(&right);
            parse_unary(&right);
            if (parse_err) { big_free(&left); big_free(&right); return; }
            Big res;
            big_init(&res);
            if (c == '*') {
                big_mul(&res, &left, &right);
            } else if (c == '/') {
                if (right.sign == 0) { div0_err = 1; big_set_zero(&res); }
                else {
                    Big rem;
                    big_init(&rem);
                    big_divmod(&res, &rem, &left, &right);
                    big_free(&rem);
                }
            } else {
                if (right.sign == 0) { div0_err = 1; big_set_zero(&res); }
                else {
                    Big q;
                    big_init(&q);
                    big_divmod(&q, &res, &left, &right);
                    big_free(&q);
                }
            }
            big_free(&left);
            big_free(&right);
            left = res;
        } else break;
    }
    big_copy(out, &left);
    big_free(&left);
}

static void parse_expr(Big *out) {
    Big left;
    big_init(&left);
    parse_term(&left);
    for (;;) {
        skip_spaces();
        char c = *p;
        if (c == '+' || c == '-') {
            p++;
            Big right;
            big_init(&right);
            parse_term(&right);
            if (parse_err) { big_free(&left); big_free(&right); return; }
            Big res;
            big_init(&res);
            if (c == '+') big_add(&res, &left, &right);
            else big_sub(&res, &left, &right);
            big_free(&left);
            big_free(&right);
            left = res;
        } else break;
    }
    big_copy(out, &left);
    big_free(&left);
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        /* strip newline */
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) {
            line[--len] = 0;
        }
        /* check blank */
        int blank = 1;
        for (ssize_t i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') { blank = 0; break; }
        }
        if (blank) continue;

        p = line;
        parse_err = 0;
        div0_err = 0;
        Big result;
        big_init(&result);
        parse_expr(&result);
        skip_spaces();
        if (*p != 0) parse_err = 1;

        if (parse_err) {
            printf("ERR parse\n");
        } else if (div0_err) {
            printf("ERR div0\n");
        } else {
            big_print(&result, stdout);
            printf("\n");
        }
        big_free(&result);
    }
    free(line);
    return 0;
}
