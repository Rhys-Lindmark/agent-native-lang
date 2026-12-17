#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    int *digits;
    int size;
    int capacity;
    int sign; // 1 for positive/zero, -1 for negative
} BigInt;

BigInt* bi_init(int cap) {
    BigInt *res = malloc(sizeof(BigInt));
    res->digits = calloc(cap, sizeof(int));
    res->size = 0;
    res->capacity = cap;
    res->sign = 1;
    return res;
}

void bi_free(BigInt *n) {
    if (!n) return;
    free(n->digits);
    free(n);
}

void bi_copy(BigInt *dst, BigInt *src) {
    dst->sign = src->sign;
    dst->size = src->size;
    for (int i = 0; i < src->size; i++) dst->digits[i] = src->digits[i];
}

void bi_from_int(BigInt *n, long long val) {
    n->size = 0;
    if (val < 0) { n->sign = -1; val = -val; } else { n->sign = 1; }
    if (val == 0) { n->digits[0] = 0; n->size = 1; return; }
    while (val > 0) {
        if (n->size == n->capacity) {
            n->capacity *= 2;
            n->digits = realloc(n->digits, n->capacity * sizeof(int));
        }
        n->digits[n->size++] = val % 10;
        val /= 10;
    }
}

int bi_compare_abs(BigInt *a, BigInt *b) {
    if (a->size != b->size) return a->size - b->size;
    for (int i = a->size - 1; i >= 0; i--)
        if (a->digits[i] != b->digits[i]) return a->digits[i] - b->digits[i];
    return 0;
}

void bi_add_abs(BigInt *res, BigInt *a, BigInt *b) {
    int carry = 0;
    int max_s = a->size > b->size ? a->size : b->size;
    res->size = 0;
    for (int i = 0; i < max_s || carry; i++) {
        if (res->size == res->capacity) {
            res->capacity *= 2;
            res->digits = realloc(res->digits, res->capacity * sizeof(int));
        }
        int sum = carry + (i < a->size ? a->digits[i] : 0) + (i < b->size ? b->digits[i] : 0);
        res->digits[res->size++] = sum % 10;
        carry = sum / 10;
    }
    while (res->size > 1 && res->digits[res->size - 1] == 0) res->size--;
}

void bi_sub_abs(BigInt *res, BigInt *a, BigInt *b) { // Assumes a >= b
    int borrow = 0;
    res->size = 0;
    for (int i = 0; i < a->size; i++) {
        int sub = a->digits[i] - borrow - (i < b->size ? b->digits[i] : 0);
        if (sub < 0) { sub += 10; borrow = 1; } else { borrow = 0; }
        res->digits[res->size++] = sub;
    }
    while (res->size > 1 && res->digits[res->size - 1] == 0) res->size--;
}

void bi_add(BigInt *res, BigInt *a, BigInt *b) {
    BigInt tmp; tmp.digits = malloc(a->capacity * 2 * sizeof(int)); tmp.capacity = a->capacity * 2;
    if (a->sign == b->sign) {
        bi_add_abs(&tmp, a, b);
        tmp.sign = a->sign;
        bi_copy(res, &tmp);
    } else {
        if (bi_compare_abs(a, b) >= 0) {
            bi_sub_abs(&tmp, a, b);
            tmp.sign = a->sign;
            bi_copy(res, &tmp);
        } else {
            bi_sub_abs(&tmp, b, a);
            tmp.sign = b->sign;
            bi_copy(res, &tmp);
        }
    }
    free(tmp.digits); free(tmp);
}

void bi_sub(BigInt *res, BigInt *a, BigInt *b) {
    BigInt neg_b = bi_init(b->capacity);
    bi_copy(&neg_b, b);
    neg_b.sign *= -1;
    bi_add(res, a, &neg_b);
    bi_free(&neg_b);
}

void bi_mul(BigInt *res, BigInt *a, BigInt *b) {
    int *old_digits = malloc(res->capacity * sizeof(int));
    int old_size = res->size;
    memcpy(old_digits, res->digits, res->capacity * sizeof(int));

    int *prod = calloc(a->size + b->size + 1, sizeof(int));
    for (int i = 0; i < a->size; i++) {
        int carry = 0;
        for (int j = 0; j < b->size || carry; j++) {
            long long cur = prod[i + j] + a->digits[i] * 1LL * (j < b->size ? b->digits[j] : 0) + carry;
            prod[i + j] = cur % 10;
            carry = cur / 10;
        }
    }
    res->sign = a->sign * b->sign;
    res->size = 0;
    for (int i = 0; i < a->size + b->size + 1; i++) {
        if (res->size == res->capacity) {
            res->capacity *= 2;
            res->digits = realloc(res->digits, res->capacity * sizeof(int));
        }
        res->digits[res->size++] = prod[i];
    }
    while (res->size > 1 && res->digits[res->size - 1] == 0) res->size--;
    if (res->size == 1 && res->digits[0] == 0) res->sign = 1;
    free(old_digits); free(prod);
}

void bi_divmod(BigInt *a, BigInt *b, BigInt *q, BigInt *r) {
    if (b->size == 1 && b->digits[0] == 0) return;
    BigInt *rem = bi_init(a->capacity);
    BigInt *quo = bi_init(a->capacity);
    int a_sign = a->sign, b_sign = b->sign;
    
    BigInt *abs_a = bi_init(a->capacity); bi_copy(abs_a, a); abs_a->sign = 1;
    BigInt *abs_b = bi_init(b->capacity); bi_copy(abs_b, b); abs_b->sign = 1;

    for (int i = a->size - 1; i >= 0; i--) {
        if (rem->size == 0 || (rem->size == 1 && rem->digits[0] == 0)) rem->size = 0;
        // Shift rem left by 1 digit
        if (rem->size > 0) {
            if (rem->size == rem->capacity) {
                rem->capacity *= 2;
                rem->digits = realloc(rem->digits, rem->capacity * sizeof(int));
            }
            for (int j = rem->size; j > 0; j--) rem->digits[j] = rem->digits[j - 1];
            rem->digits[0] = 0;
        }
        rem->digits[0] = abs_a->digits[i];
        rem->size++;
        while (rem->size > 1 && rem->digits[rem->size - 1] == 0) rem->size--;
        if (rem->size == 0) { rem->digits[0] = 0; rem->size = 1; }

        int d = 0, low = 0, high = 9;
        while (low <= high) {
            int mid = (low + high) / 2;
            BigInt *mid_b = bi_init(abs_b->capacity + 1);
            bi_from_int(mid_b, mid);
            bi_mul(mid_b, mid_b, abs_b);
            if (bi_compare_abs(rem, mid_b) >= 0) { d = mid; low = mid + 1; }
            else high = mid - 1;
            bi_free(mid_b);
        }
        if (quo->size == quo->capacity) {
            quo->capacity *= 2;
            quo->digits = realloc(quo->digits, quo->capacity * sizeof(int));
        }
        quo->digits[quo->size++] = d;
        BigInt *d_b = bi_init(abs_b->capacity + 1);
        bi_from_int(d_b, d);
        bi_mul(d_b, d_b, abs_b);
        BigInt tmp_rem; tmp_rem.digits = malloc(rem->capacity * sizeof(int)); tmp_rem.capacity = rem->capacity;
        bi_sub_abs(&tmp_rem, rem, d_b);
        bi_copy(rem, &tmp_rem);
        free(tmp_rem.digits); bi_free(d_b);
    }
    
    // Reverse quo
    int *rev_digits = malloc(quo->size * sizeof(int));
    for (int i = 0; i < quo->size; i++) rev_digits[i] = quo->digits[quo->size - 1 - i];
    free(quo->digits);
    quo->digits = rev_digits;
    while (quo->size > 1 && quo->digits[quo->size - 1] == 0) quo->size--;
    if (quo->size == 0) { quo->digits[0] = 0; quo->size = 1; }
    quo->sign = a_sign * b_sign;
    if (quo->size == 1 && quo->digits[0] == 0) quo->sign = 1;
    
    rem->sign = a_sign;
    if (rem->size == 1 && rem->digits[0] == 0) rem->sign = 1;

    bi_copy(q, quo); bi_copy(r, rem);
    bi_free(abs_a); bi_free(abs_b); bi_free(quo); bi_free(rem);
}

void bi_print(BigInt *n) {
    if (n->sign == -1 && !(n->size == 1 && n->digits[0] == 0)) printf("-");
    for (int i = n->size - 1; i >= 0; i--) printf("%d", n->digits[i]);
    printf("\n");
}

typedef struct {
    const char *input;
    int pos;
    int error;
} Parser;

BigInt* parse_expr(Parser *p);

BigInt* parse_atom(Parser *p) {
    while (isspace(*p->input)) p->input++;
    if (*p->input == '(') {
        p->input++;
        BigInt *res = parse_expr(p);
        while (isspace(*p->input)) p->input++;
        if (*p->input != ')') { p->error = 1; } else { p->input++; }
        return res;
    } else if (isdigit(*p->input)) {
        BigInt *res = bi_init(10);
        while (isdigit(*p->input)) {
            int digit = *p->input - '0';
            BigInt *ten = bi_init(10); bi_from_int(ten, 10);
            bi_mul(res, res, ten);
            bi_from_int(ten, digit);
            bi_add(res, res, ten);
            bi_free(ten);
            p->input++;
        }
        return res;
    } else {
        p->error = 1;
        return bi_init(10);
    }
}

BigInt* parse_unary(Parser *p) {
    while (isspace(*p->input)) p->input++;
    if (*p->input == '-') {
        p->input++;
        BigInt *res = parse_unary(p);
        res->sign *= -1;
        if (res->size == 1 && res->digits[0] == 0) res->sign = 1;
        return res;
    }
    return parse_atom(p);
}

BigInt* parse_term(Parser *p) {
    BigInt *res = parse_unary(p);
    while (1) {
        while (isspace(*p->input)) p->input++;
        char op = *p->input;
        if (op != '*' && op != '/' && op != '%') break;
        p->input++;
        BigInt *rhs = parse_unary(p);
        if (op == '*') {
            bi_mul(res, res, rhs);
        } else {
            if (rhs->size == 1 && rhs->digits[0] == 0) {
                p->error = 0; // a special flag for div0
                res->sign = -999; // marker for div0
            } else {
                BigInt *q = bi_init(res->capacity), *r = bi_init(res->capacity);
                bi_divmod(res, rhs, q, r);
                bi_copy(res, op == '/' ? q : r);
                bi_free(q); bi_free(r);
            }
        }
        bi_free(rhs);
        if (res->sign == -999) { p->error = 2; break; }
    }
    return res;
}

BigInt* parse_expr(Parser *p) {
    BigInt *res = parse_term(p);
    while (1) {
        while (isspace(*p->input)) p->input++;
        char op = *p->input;
        if (op != '+' && op != '-') break;
        p->input++;
        BigInt *rhs = parse_term(p);
        if (op == '+') bi_add(res, res, rhs);
        else bi_sub(res, res, rhs);
        bi_free(rhs);
        if (p->error == 2) break;
    }
    return res;
}

int main() {
    char line[4096];
    while (fgets(line, sizeof(line), stdin)) {
        char *trimmed = line;
        while (*trimmed == ' ' || *trimmed == '\t') trimmed++;
        if (*trimmed == '\n' || *trimmed == '\0' || *trimmed == '\r') {
            if (*trimmed == '\n') { /* ignore blank */ } else if (*trimmed != '\0') { /* ignore */ }
            if (*trimmed == '\n' || *trimmed == '\0') {
                if (*trimmed == '\0' && line[0] == '\0') continue;
                if (*trimmed == '\n' || *trimmed == '\r' || *trimmed == '\0') {
                    int all_space = 1;
                    for(int i=0; line[i]; i++) if(!isspace(line[i])) all_space = 0;
                    if (all_space) continue;
                }
            }
        }
        
        Parser p = {trimmed, 0, 0};
        BigInt *res = parse_expr(&p);
        while (isspace(*p.input)) p.input++;
        if (*p.input != '\n' && *p.input != '\r' && *p.input != '\0') p.error = 1;

        if (p.error == 1) printf("ERR parse\n");
        else if (p.error == 2 || res->sign == -999) printf("ERR div0\n");
        else bi_print(res);
        bi_free(res);
    }
    return 0;
}

