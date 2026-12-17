#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Arbitrary precision integers using sign + magnitude base 10^9 limbs. */

typedef struct {
    int sign;      /* -1, 0, 1 */
    int n;         /* number of limbs */
    int cap;
    unsigned int *d; /* little-endian limbs, each < 10^9 */
} Big;

#define BASE 1000000000u

static void big_init(Big *b) {
    b->sign = 0;
    b->n = 0;
    b->cap = 0;
    b->d = NULL;
}

static void big_free(Big *b) {
    free(b->d);
    b->d = NULL;
    b->n = b->cap = 0;
    b->sign = 0;
}

static void big_reserve(Big *b, int cap) {
    if (cap > b->cap) {
        int nc = b->cap ? b->cap : 4;
        while (nc < cap) nc *= 2;
        b->d = realloc(b->d, (size_t)nc * sizeof(unsigned int));
        b->cap = nc;
    }
}

static void big_trim(Big *b) {
    while (b->n > 0 && b->d[b->n - 1] == 0) b->n--;
    if (b->n == 0) b->sign = 0;
}

static void big_set_si(Big *b, long v) {
    b->n = 0;
    if (v == 0) { b->sign = 0; return; }
    b->sign = v < 0 ? -1 : 1;
    unsigned long uv = v < 0 ? (unsigned long)(-(v + 1)) + 1 : (unsigned long)v;
    big_reserve(b, 4);
    while (uv) {
        b->d[b->n++] = (unsigned int)(uv % BASE);
        uv /= BASE;
    }
}

static void big_copy(Big *dst, const Big *src) {
    dst->sign = src->sign;
    dst->n = src->n;
    big_reserve(dst, src->n);
    if (src->n) memcpy(dst->d, src->d, (size_t)src->n * sizeof(unsigned int));
}

/* compare magnitudes */
static int mag_cmp(const Big *a, const Big *b) {
    if (a->n != b->n) return a->n < b->n ? -1 : 1;
    for (int i = a->n - 1; i >= 0; i--) {
        if (a->d[i] != b->d[i]) return a->d[i] < b->d[i] ? -1 : 1;
    }
    return 0;
}

static void mag_add(Big *r, const Big *a, const Big *b) {
    int n = a->n > b->n ? a->n : b->n;
    big_reserve(r, n + 1);
    unsigned long carry = 0;
    for (int i = 0; i < n; i++) {
        unsigned long s = carry;
        if (i < a->n) s += a->d[i];
        if (i < b->n) s += b->d[i];
        r->d[i] = (unsigned int)(s % BASE);
        carry = s / BASE;
    }
    r->n = n;
    if (carry) r->d[r->n++] = (unsigned int)carry;
}

/* a - b, requires |a| >= |b| */
static void mag_sub(Big *r, const Big *a, const Big *b) {
    big_reserve(r, a->n);
    long borrow = 0;
    for (int i = 0; i < a->n; i++) {
        long s = (long)a->d[i] - borrow - (i < b->n ? (long)b->d[i] : 0);
        if (s < 0) { s += BASE; borrow = 1; } else borrow = 0;
        r->d[i] = (unsigned int)s;
    }
    r->n = a->n;
    big_trim(r);
}

static void big_add(Big *r, const Big *a, const Big *b) {
    if (a->sign == 0) { big_copy(r, b); return; }
    if (b->sign == 0) { big_copy(r, a); return; }
    if (a->sign == b->sign) {
        mag_add(r, a, b);
        r->sign = a->sign;
    } else {
        int c = mag_cmp(a, b);
        if (c == 0) { r->n = 0; r->sign = 0; return; }
        if (c > 0) { mag_sub(r, a, b); r->sign = a->sign; }
        else { mag_sub(r, b, a); r->sign = b->sign; }
    }
}

static void big_neg(Big *r, const Big *a) {
    big_copy(r, a);
    r->sign = -r->sign;
}

static void big_sub(Big *r, const Big *a, const Big *b) {
    Big nb;
    big_init(&nb);
    big_neg(&nb, b);
    big_add(r, a, &nb);
    big_free(&nb);
}

static void big_mul(Big *r, const Big *a, const Big *b) {
    if (a->sign == 0 || b->sign == 0) { r->n = 0; r->sign = 0; return; }
    int n = a->n + b->n;
    big_reserve(r, n);
    memset(r->d, 0, (size_t)n * sizeof(unsigned int));
    for (int i = 0; i < a->n; i++) {
        unsigned long long carry = 0;
        unsigned long long ai = a->d[i];
        for (int j = 0; j < b->n; j++) {
            unsigned long long cur = (unsigned long long)r->d[i + j] + ai * b->d[j] + carry;
            r->d[i + j] = (unsigned int)(cur % BASE);
            carry = cur / BASE;
        }
        int k = i + b->n;
        while (carry) {
            unsigned long long cur = (unsigned long long)r->d[k] + carry;
            r->d[k] = (unsigned int)(cur % BASE);
            carry = cur / BASE;
            k++;
        }
    }
    r->n = n;
    big_trim(r);
    r->sign = a->sign * b->sign;
}

/* magnitude division: q = a / b, rem = a % b (magnitudes only) */
static void mag_divmod(Big *q, Big *rem, const Big *a, const Big *b) {
    /* simple long division, base 10^9, using binary search on each limb */
    Big cur;
    big_init(&cur);
    big_reserve(&cur, a->n + 1);
    big_reserve(q, a->n + 1);
    q->n = a->n;
    memset(q->d, 0, (size_t)q->n * sizeof(unsigned int));
    /* process from most significant limb */
    for (int i = a->n - 1; i >= 0; i--) {
        /* cur = cur * BASE + a->d[i] */
        if (cur.n > 0 || a->d[i] != 0) {
            big_reserve(&cur, cur.n + 1);
            memmove(cur.d + 1, cur.d, (size_t)cur.n * sizeof(unsigned int));
            cur.d[0] = a->d[i];
            cur.n++;
            /* trim not needed, but keep canonical */
            while (cur.n > 0 && cur.d[cur.n - 1] == 0) cur.n--;
        }
        /* find largest digit d such that b*d <= cur */
        unsigned int lo = 0, hi = BASE - 1, best = 0;
        Big t;
        big_init(&t);
        while (lo <= hi) {
            unsigned int mid = lo + (hi - lo) / 2;
            /* t = b * mid */
            big_reserve(&t, b->n + 2);
            unsigned long long carry = 0;
            for (int j = 0; j < b->n; j++) {
                unsigned long long x = (unsigned long long)b->d[j] * mid + carry;
                t.d[j] = (unsigned int)(x % BASE);
                carry = x / BASE;
            }
            int tn = b->n;
            while (carry) { t.d[tn++] = (unsigned int)(carry % BASE); carry /= BASE; }
            t.n = tn;
            big_trim(&t);
            if (mag_cmp(&t, &cur) <= 0) { best = mid; lo = mid + 1; if (mid == BASE - 1) break; }
            else { if (mid == 0) break; hi = mid - 1; }
        }
        q->d[i] = best;
        /* cur -= b * best */
        if (best) {
            Big t;
            big_init(&t);
            big_reserve(&t, b->n + 2);
            unsigned long long carry = 0;
            for (int j = 0; j < b->n; j++) {
                unsigned long long x = (unsigned long long)b->d[j] * best + carry;
                t.d[j] = (unsigned int)(x % BASE);
                carry = x / BASE;
            }
            int tn = b->n;
            while (carry) { t.d[tn++] = (unsigned int)(carry % BASE); carry /= BASE; }
            t.n = tn;
            big_trim(&t);
            mag_sub(&cur, &cur, &t);
            big_free(&t);
        }
        big_free(&t);
    }
    q->n = a->n;
    big_trim(q);
    big_copy(rem, &cur);
    big_free(&cur);
}

/* truncated division: q = a / b, r = a % b, sign of r matches a */
static int big_divmod(Big *q, Big *r, const Big *a, const Big *b) {
    /* returns 0 on success, -1 if b == 0 */
    if (b->sign == 0) return -1;
    if (a->sign == 0) {
        q->n = 0; q->sign = 0;
        r->n = 0; r->sign = 0;
        return 0;
    }
    Big aq, ar;
    big_init(&aq); big_init(&ar);
    mag_divmod(&aq, &ar, a, b);
    aq.sign = a->sign * b->sign;
    if (aq.n == 0) aq.sign = 0;
    ar.sign = a->sign;
    if (ar.n == 0) ar.sign = 0;
    big_copy(q, &aq);
    big_copy(r, &ar);
    big_free(&aq); big_free(&ar);
    return 0;
}

static void big_print(const Big *b, FILE *f) {
    if (b->sign == 0) { fputc('0', f); return; }
    if (b->sign < 0) fputc('-', f);
    fprintf(f, "%u", b->d[b->n - 1]);
    for (int i = b->n - 2; i >= 0; i--) fprintf(f, "%09u", b->d[i]);
}

/* ---- Parser / evaluator ---- */

typedef struct {
    const char *s;
    int pos;
    int len;
    int err;       /* 1 = parse error, 2 = div0 */
    Big *val;      /* result */
} Ctx;

static void skip_spaces(Ctx *c) {
    while (c->pos < c->len && c->s[c->pos] == ' ') c->pos++;
}

static int parse_expr(Ctx *c, Big *out);

static int parse_atom(Ctx *c, Big *out) {
    skip_spaces(c);
    if (c->pos >= c->len) return 0;
    char ch = c->s[c->pos];
    if (ch >= '0' && ch <= '9') {
        Big r;
        big_init(&r);
        /* parse digits */
        int start = c->pos;
        while (c->pos < c->len && c->s[c->pos] >= '0' && c->s[c->pos] <= '9') c->pos++;
        int nd = c->pos - start;
        /* build from digits */
        big_reserve(&r, nd / 9 + 2);
        r.n = 0;
        /* process in chunks of 9 from the right */
        int i = c->pos;
        while (i > start) {
            int j = i - 9;
            if (j < start) j = start;
            unsigned int v = 0;
            for (int k = j; k < i; k++) v = v * 10 + (unsigned int)(c->s[k] - '0');
            big_reserve(&r, r.n + 1);
            r.d[r.n++] = v;
            i = j;
        }
        big_trim(&r);
        if (r.n == 0) r.sign = 0; else r.sign = 1;
        big_copy(out, &r);
        big_free(&r);
        return 1;
    }
    if (ch == '(') {
        c->pos++;
        if (!parse_expr(c, out)) return 0;
        skip_spaces(c);
        if (c->pos >= c->len || c->s[c->pos] != ')') return 0;
        c->pos++;
        return 1;
    }
    return 0;
}

static int parse_unary(Ctx *c, Big *out) {
    skip_spaces(c);
    if (c->pos < c->len && c->s[c->pos] == '-') {
        c->pos++;
        Big t;
        big_init(&t);
        if (!parse_unary(c, &t)) { big_free(&t); return 0; }
        big_neg(out, &t);
        big_free(&t);
        return 1;
    }
    return parse_atom(c, out);
}

static int parse_term(Ctx *c, Big *out) {
    Big acc;
    big_init(&acc);
    if (!parse_unary(c, &acc)) { big_free(&acc); return 0; }
    for (;;) {
        skip_spaces(c);
        if (c->pos >= c->len) break;
        char op = c->s[c->pos];
        if (op != '*' && op != '/' && op != '%') break;
        c->pos++;
        Big rhs;
        big_init(&rhs);
        if (!parse_unary(c, &rhs)) { big_free(&rhs); big_free(&acc); return 0; }
        Big res;
        big_init(&res);
        if (op == '*') {
            big_mul(&res, &acc, &rhs);
        } else {
            Big q, r;
            big_init(&q); big_init(&r);
            if (big_divmod(&q, &r, &acc, &rhs) < 0) {
                c->err = 2;
                big_free(&q); big_free(&r);
                big_free(&res); big_free(&rhs); big_free(&acc);
                return 1; /* signal we consumed but div0 */
            }
            if (op == '/') {
                big_copy(&res, &q);
            } else {
                big_copy(&res, &r);
            }
            big_free(&q); big_free(&r);
        }
        big_free(&acc);
        big_copy(&acc, &res);
        big_free(&res);
        big_free(&rhs);
        if (c->err) return 1;
    }
    big_copy(out, &acc);
    big_free(&acc);
    return 1;
}

static int parse_expr(Ctx *c, Big *out) {
    Big acc;
    big_init(&acc);
    if (!parse_term(c, &acc)) { big_free(&acc); return 0; }
    for (;;) {
        skip_spaces(c);
        if (c->pos >= c->len) break;
        char op = c->s[c->pos];
        if (op != '+' && op != '-') break;
        c->pos++;
        Big rhs;
        big_init(&rhs);
        if (!parse_term(c, &rhs)) { big_free(&rhs); big_free(&acc); return 0; }
        Big res;
        big_init(&res);
        if (op == '+') big_add(&res, &acc, &rhs);
        else big_sub(&res, &acc, &rhs);
        big_free(&acc);
        big_copy(&acc, &res);
        big_free(&res);
        big_free(&rhs);
        if (c->err) return 1;
    }
    big_copy(out, &acc);
    big_free(&acc);
    return 1;
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t nread;
    while ((nread = getline(&line, &cap, stdin)) != -1) {
        /* strip newline and CR */
        while (nread > 0 && (line[nread - 1] == '\n' || line[nread - 1] == '\r')) {
            line[--nread] = '\0';
        }
        /* check blank */
        int blank = 1;
        for (int i = 0; i < nread; i++) {
            if (line[i] != ' ' && line[i] != '\t') { blank = 0; break; }
        }
        if (blank) continue;

        Ctx c;
        c.s = line;
        c.pos = 0;
        c.len = (int)nread;
        c.err = 0;
        Big result;
        big_init(&result);

        int ok = parse_expr(&c, &result);
        if (ok && !c.err) {
            skip_spaces(&c);
            if (c.pos != c.len) ok = 0;
        }
        if (!ok) {
            printf("ERR parse\n");
        } else if (c.err == 2) {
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
