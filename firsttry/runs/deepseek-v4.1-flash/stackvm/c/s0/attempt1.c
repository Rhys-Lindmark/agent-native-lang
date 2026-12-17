#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>

/* ---------- Big integer (signed, arbitrary precision) ---------- */
typedef struct {
    int sign;      /* 1, -1, or 0 */
    int len;       /* number of limbs used */
    int cap;
    uint32_t *d;   /* little-endian base 2^32 */
} BigInt;

static BigInt *bi_new(void) {
    BigInt *b = malloc(sizeof(BigInt));
    b->sign = 0; b->len = 0; b->cap = 4;
    b->d = calloc(b->cap, sizeof(uint32_t));
    return b;
}

static void bi_free(BigInt *b) { if (b) { free(b->d); free(b); } }

static void bi_reserve(BigInt *b, int n) {
    if (n > b->cap) {
        while (b->cap < n) b->cap *= 2;
        b->d = realloc(b->d, b->cap * sizeof(uint32_t));
    }
}

static void bi_trim(BigInt *b) {
    while (b->len > 0 && b->d[b->len-1] == 0) b->len--;
    if (b->len == 0) b->sign = 0;
}

static BigInt *bi_from_i64(int64_t v) {
    BigInt *b = bi_new();
    if (v == 0) return b;
    b->sign = v < 0 ? -1 : 1;
    uint64_t u = v < 0 ? (uint64_t)(-(v+1)) + 1 : (uint64_t)v;
    bi_reserve(b, 2);
    b->d[0] = (uint32_t)(u & 0xffffffffu);
    b->d[1] = (uint32_t)(u >> 32);
    b->len = 2;
    bi_trim(b);
    return b;
}

static BigInt *bi_copy(const BigInt *a) {
    BigInt *b = bi_new();
    bi_reserve(b, a->len + 1);
    memcpy(b->d, a->d, a->len * sizeof(uint32_t));
    b->len = a->len;
    b->sign = a->sign;
    return b;
}

/* compare absolute values */
static int bi_cmp_abs(const BigInt *a, const BigInt *b) {
    if (a->len != b->len) return a->len < b->len ? -1 : 1;
    for (int i = a->len - 1; i >= 0; i--)
        if (a->d[i] != b->d[i]) return a->d[i] < b->d[i] ? -1 : 1;
    return 0;
}

static int bi_cmp(const BigInt *a, const BigInt *b) {
    if (a->sign != b->sign) return a->sign < b->sign ? -1 : 1;
    if (a->sign == 0) return 0;
    int c = bi_cmp_abs(a, b);
    return a->sign > 0 ? c : -c;
}

/* a += b (both non-negative absolute add, sign handled by caller) */
static void bi_add_abs(BigInt *a, const BigInt *b) {
    int n = a->len > b->len ? a->len : b->len;
    bi_reserve(a, n + 1);
    uint64_t carry = 0;
    for (int i = 0; i < n; i++) {
        uint64_t x = (i < a->len ? a->d[i] : 0) + (i < b->len ? b->d[i] : 0) + carry;
        a->d[i] = (uint32_t)(x & 0xffffffffu);
        carry = x >> 32;
    }
    a->d[n] = (uint32_t)carry;
    a->len = n + (carry ? 1 : 0);
    bi_trim(a);
}

/* a -= b, requires |a| >= |b|, both non-negative */
static void bi_sub_abs(BigInt *a, const BigInt *b) {
    int64_t borrow = 0;
    for (int i = 0; i < a->len; i++) {
        int64_t x = (int64_t)a->d[i] - (i < b->len ? b->d[i] : 0) - borrow;
        if (x < 0) { x += ((int64_t)1 << 32); borrow = 1; }
        else borrow = 0;
        a->d[i] = (uint32_t)x;
    }
    bi_trim(a);
}

static BigInt *bi_add(const BigInt *a, const BigInt *b) {
    BigInt *r = bi_new();
    if (a->sign == 0) return bi_copy(b);
    if (b->sign == 0) return bi_copy(a);
    if (a->sign == b->sign) {
        r = bi_copy(a);
        bi_add_abs(r, b);
        r->sign = a->sign;
        return r;
    }
    int c = bi_cmp_abs(a, b);
    if (c == 0) return r; /* zero */
    if (c > 0) {
        r = bi_copy(a);
        bi_sub_abs(r, b);
        r->sign = a->sign;
    } else {
        r = bi_copy(b);
        bi_sub_abs(r, a);
        r->sign = b->sign;
    }
    bi_trim(r);
    return r;
}

static BigInt *bi_neg(const BigInt *a) {
    BigInt *r = bi_copy(a);
    r->sign = -r->sign;
    return r;
}

static BigInt *bi_sub(const BigInt *a, const BigInt *b) {
    BigInt *nb = bi_neg(b);
    BigInt *r = bi_add(a, nb);
    bi_free(nb);
    return r;
}

static BigInt *bi_mul(const BigInt *a, const BigInt *b) {
    BigInt *r = bi_new();
    if (a->sign == 0 || b->sign == 0) return r;
    bi_reserve(r, a->len + b->len + 1);
    int n = a->len + b->len;
    for (int i = 0; i < n; i++) r->d[i] = 0;
    r->len = n;
    for (int i = 0; i < a->len; i++) {
        uint64_t carry = 0;
        for (int j = 0; j < b->len; j++) {
            uint64_t cur = (uint64_t)a->d[i] * b->d[j] + r->d[i+j] + carry;
            r->d[i+j] = (uint32_t)(cur & 0xffffffffu);
            carry = cur >> 32;
        }
        int k = i + b->len;
        while (carry) {
            uint64_t cur = (uint64_t)r->d[k] + carry;
            r->d[k] = (uint32_t)(cur & 0xffffffffu);
            carry = cur >> 32;
            k++;
        }
    }
    r->sign = a->sign * b->sign;
    bi_trim(r);
    return r;
}

/* unsigned long division: q = a/b, r = a%b, a,b non-negative, b != 0 */
static void bi_divmod_abs(const BigInt *a, const BigInt *b, BigInt *q, BigInt *r) {
    /* simple long division bit by bit (slow but correct) */
    bi_reserve(q, a->len + 1);
    for (int i = 0; i <= a->len; i++) q->d[i] = 0;
    q->len = a->len + 1;
    q->sign = 1;

    BigInt *rem = bi_new();
    for (int i = a->len * 32 - 1; i >= 0; i--) {
        /* rem = rem << 1 */
        bi_reserve(rem, rem->len + 1);
        uint32_t carry = 0;
        for (int j = 0; j < rem->len; j++) {
            uint32_t nc = rem->d[j] >> 31;
            rem->d[j] = (rem->d[j] << 1) | carry;
            carry = nc;
        }
        if (carry) { rem->d[rem->len] = carry; rem->len++; }
        /* rem |= bit i of a */
        int word = i / 32, bit = i % 32;
        if (word < a->len && ((a->d[word] >> bit) & 1)) {
            if (rem->len == 0) { rem->d[0] = 1; rem->len = 1; }
            else rem->d[0] |= 1;
        }
        rem->sign = rem->len ? 1 : 0;
        bi_trim(rem);
        if (bi_cmp_abs(rem, b) >= 0) {
            bi_sub_abs(rem, b);
            q->d[word] |= (1u << bit);
        }
    }
    bi_trim(q);
    if (q->len == 0) q->sign = 0;
    /* copy rem to r */
    bi_reserve(r, rem->len + 1);
    memcpy(r->d, rem->d, rem->len * sizeof(uint32_t));
    r->len = rem->len;
    r->sign = rem->sign;
    bi_free(rem);
}

/* truncated division toward zero */
static void bi_divmod(const BigInt *a, const BigInt *b, BigInt *q, BigInt *r) {
    if (a->sign == 0) {
        q->sign = 0; q->len = 0;
        r->sign = 0; r->len = 0;
        return;
    }
    BigInt *aa = bi_copy(a); aa->sign = 1;
    BigInt *bb = bi_copy(b); bb->sign = 1;
    bi_divmod_abs(aa, bb, q, r);
    q->sign = (q->len ? a->sign * b->sign : 0);
    r->sign = (r->len ? a->sign : 0);
    bi_free(aa); bi_free(bb);
}

static BigInt *bi_from_str(const char *s, int *ok) {
    *ok = 0;
    if (!s || !*s) return NULL;
    int neg = 0;
    if (*s == '-') { neg = 1; s++; }
    else if (*s == '+') { s++; }
    if (!*s) return NULL;
    BigInt *r = bi_new();
    for (; *s; s++) {
        if (*s < '0' || *s > '9') { bi_free(r); return NULL; }
        /* r = r*10 + digit */
        uint64_t carry = (uint64_t)(*s - '0');
        for (int i = 0; i < r->len; i++) {
            uint64_t x = (uint64_t)r->d[i] * 10 + carry;
            r->d[i] = (uint32_t)(x & 0xffffffffu);
            carry = x >> 32;
        }
        while (carry) {
            bi_reserve(r, r->len + 1);
            r->d[r->len++] = (uint32_t)(carry & 0xffffffffu);
            carry >>= 32;
        }
        if (r->len == 0) { r->d[0] = 0; r->len = 1; }
    }
    bi_trim(r);
    if (r->len) r->sign = neg ? -1 : 1;
    *ok = 1;
    return r;
}

static void bi_print(const BigInt *a) {
    if (a->sign == 0) { putchar('0'); return; }
    if (a->sign < 0) putchar('-');
    BigInt *t = bi_copy(a); t->sign = 1;
    /* repeated division by 10^9 */
    char *buf = malloc(1);
    int buflen = 0, bufcap = 1;
    BigInt *ten9 = bi_from_i64(1000000000LL);
    while (t->len > 0) {
        BigInt *q = bi_new(), *r = bi_new();
        bi_divmod_abs(t, ten9, q, r);
        uint32_t val = r->len ? r->d[0] : 0;
        for (int k = 0; k < 9; k++) {
            if (buflen == bufcap) { bufcap *= 2; buf = realloc(buf, bufcap); }
            buf[buflen++] = '0' + (val % 10);
            val /= 10;
            if (t->len == 0 && q->len == 0 && val == 0) {
                /* stop after first digit if whole number is zero */
                /* but we need to keep going if t was nonzero */
            }
        }
        bi_free(t); t = q; bi_free(r);
        if (t->len == 0) {
            /* strip leading zeros in buf (from top) */
            while (buflen > 1 && buf[buflen-1] == '0') buflen--;
            break;
        }
    }
    for (int i = buflen - 1; i >= 0; i--) putchar(buf[i]);
    free(buf);
    bi_free(t);
    bi_free(ten9);
}

/* ---------- Program representation ---------- */
typedef enum {
    OP_PUSH, OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_MOD,
    OP_LT, OP_EQ, OP_DUP, OP_SWAP, OP_OVER, OP_DROP,
    OP_PRINT, OP_JMP, OP_JZ, OP_CALL, OP_RET, OP_HALT
} OpCode;

typedef struct {
    OpCode op;
    char *label;   /* for jump/call */
    BigInt *num;   /* for push */
} Instr;

typedef struct {
    char *name;
    int pos;
} Label;

static Instr *prog = NULL;
static int prog_len = 0, prog_cap = 0;
static Label *labels = NULL;
static int label_len = 0, label_cap = 0;

static void add_instr(Instr in) {
    if (prog_len == prog_cap) {
        prog_cap = prog_cap ? prog_cap * 2 : 64;
        prog = realloc(prog, prog_cap * sizeof(Instr));
    }
    prog[prog_len++] = in;
}

static void add_label(const char *name, int pos) {
    if (label_len == label_cap) {
        label_cap = label_cap ? label_cap * 2 : 16;
        labels = realloc(labels, label_cap * sizeof(Label));
    }
    labels[label_len].name = strdup(name);
    labels[label_len].pos = pos;
    label_len++;
}

static int find_label(const char *name) {
    for (int i = 0; i < label_len; i++)
        if (strcmp(labels[i].name, name) == 0) return labels[i].pos;
    return -1;
}

static int is_ident_start(int c) { return isalpha(c) || c == '_'; }
static int is_ident_char(int c) { return isalnum(c) || c == '_'; }

/* ---------- Main ---------- */
int main(void) {
    char *line = NULL;
    size_t linecap = 0;
    ssize_t linelen;

    while ((linelen = getline(&line, &linecap, stdin)) != -1) {
        /* strip comment */
        char *hash = strchr(line, '#');
        if (hash) *hash = '\0';
        /* strip whitespace */
        char *s = line;
        while (*s && isspace((unsigned char)*s)) s++;
        char *e = s + strlen(s);
        while (e > s && isspace((unsigned char)e[-1])) e--;
        *e = '\0';
        if (*s == '\0') continue;

        /* check for label definition: name: */
        char *colon = strchr(s, ':');
        if (colon && colon[1] == '\0') {
            /* ensure everything before : is a valid identifier */
            int ok = 1;
            char *p = s;
            if (!is_ident_start((unsigned char)*p)) ok = 0;
            else {
                p++;
                while (*p) {
                    if (!is_ident_char((unsigned char)*p)) { ok = 0; break; }
                    p++;
                }
            }
            if (ok) {
                *colon = '\0';
                add_label(s, prog_len);
                continue;
            }
        }

        /* parse instruction */
        char *tokens[8];
        int ntokens = 0;
        char *p = s;
        while (*p && ntokens < 8) {
            while (*p && isspace((unsigned char)*p)) p++;
            if (!*p) break;
            tokens[ntokens++] = p;
            while (*p && !isspace((unsigned char)*p)) p++;
            if (*p) *p++ = '\0';
        }

        Instr in;
        memset(&in, 0, sizeof(in));
        const char *op = tokens[0];

        #define OP_IS(x) (strcmp(op, x) == 0)
        if (OP_IS("push")) {
            if (ntokens != 2) { printf("ERR bad instruction\n"); return 0; }
            int ok;
            BigInt *v = bi_from_str(tokens[1], &ok);
            if (!ok) { printf("ERR bad instruction\n"); return 0; }
            in.op = OP_PUSH; in.num = v;
        } else if (OP_IS("add")) { if (ntokens != 1) goto bad; in.op = OP_ADD; }
        else if (OP_IS("sub")) { if (ntokens != 1) goto bad; in.op = OP_SUB; }
        else if (OP_IS("mul")) { if (ntokens != 1) goto bad; in.op = OP_MUL; }
        else if (OP_IS("div")) { if (ntokens != 1) goto bad; in.op = OP_DIV; }
        else if (OP_IS("mod")) { if (ntokens != 1) goto bad; in.op = OP_MOD; }
        else if (OP_IS("lt")) { if (ntokens != 1) goto bad; in.op = OP_LT; }
        else if (OP_IS("eq")) { if (ntokens != 1) goto bad; in.op = OP_EQ; }
        else if (OP_IS("dup")) { if (ntokens != 1) goto bad; in.op = OP_DUP; }
        else if (OP_IS("swap")) { if (ntokens != 1) goto bad; in.op = OP_SWAP; }
        else if (OP_IS("over")) { if (ntokens != 1) goto bad; in.op = OP_OVER; }
        else if (OP_IS("drop")) { if (ntokens != 1) goto bad; in.op = OP_DROP; }
        else if (OP_IS("print")) { if (ntokens != 1) goto bad; in.op = OP_PRINT; }
        else if (OP_IS("halt")) { if (ntokens != 1) goto bad; in.op = OP_HALT; }
        else if (OP_IS("jmp")) { if (ntokens != 2) goto bad; in.op = OP_JMP; in.label = strdup(tokens[1]); }
        else if (OP_IS("jz")) { if (ntokens != 2) goto bad; in.op = OP_JZ; in.label = strdup(tokens[1]); }
        else if (OP_IS("call")) { if (ntokens != 2) goto bad; in.op = OP_CALL; in.label = strdup(tokens[1]); }
        else if (OP_IS("ret")) { if (ntokens != 1) goto bad; in.op = OP_RET; }
        else goto bad;

        add_instr(in);
        continue;
    bad:
        printf("ERR bad instruction\n");
        return 0;
    }
    free(line);

    /* Check duplicate labels */
    for (int i = 0; i < label_len; i++)
        for (int j = i + 1; j < label_len; j++)
            if (strcmp(labels[i].name, labels[j].name) == 0) {
                printf("ERR duplicate label\n");
                return 0;
            }

    /* Check unknown labels */
    for (int i = 0; i < prog_len; i++) {
        if (prog[i].op == OP_JMP || prog[i].op == OP_JZ || prog[i].op == OP_CALL) {
            if (find_label(prog[i].label) < 0) {
                printf("ERR unknown label\n");
                return 0;
            }
        }
    }

    /* Execute */
    BigInt **stack = NULL;
    int sp = 0, stack_cap = 0;
    int *callstack = NULL;
    int csp = 0, call_cap = 0;
    int pc = 0;
    long long steps = 0;

    #define PUSH(v) do { \
        if (sp == stack_cap) { stack_cap = stack_cap ? stack_cap * 2 : 64; stack = realloc(stack, stack_cap * sizeof(BigInt*)); } \
        stack[sp++] = (v); \
    } while (0)

    #define NEED(n) do { if (sp < (n)) { printf("ERR stack underflow\n"); goto done; } } while (0)

    while (pc < prog_len) {
        if (++steps > 100000) { printf("ERR step limit\n"); goto done; }
        Instr *in = &prog[pc];
        switch (in->op) {
            case OP_PUSH: PUSH(bi_copy(in->num)); pc++; break;
            case OP_ADD: {
                NEED(2);
                BigInt *b = stack[--sp], *a = stack[--sp];
                BigInt *r = bi_add(a, b);
                bi_free(a); bi_free(b);
                PUSH(r); pc++; break;
            }
            case OP_SUB: {
                NEED(2);
                BigInt *b = stack[--sp], *a = stack[--sp];
                BigInt *r = bi_sub(a, b);
                bi_free(a); bi_free(b);
                PUSH(r); pc++; break;
            }
            case OP_MUL: {
                NEED(2);
                BigInt *b = stack[--sp], *a = stack[--sp];
                BigInt *r = bi_mul(a, b);
                bi_free(a); bi_free(b);
                PUSH(r); pc++; break;
            }
            case OP_DIV: {
                NEED(2);
                BigInt *b = stack[--sp], *a = stack[--sp];
                if (b->sign == 0) { bi_free(a); bi_free(b); printf("ERR division by zero\n"); goto done; }
                BigInt *q = bi_new(), *r = bi_new();
                bi_divmod(a, b, q, r);
                bi_free(a); bi_free(b); bi_free(r);
                PUSH(q); pc++; break;
            }
            case OP_MOD: {
                NEED(2);
                BigInt *b = stack[--sp], *a = stack[--sp];
                if (b->sign == 0) { bi_free(a); bi_free(b); printf("ERR division by zero\n"); goto done; }
                BigInt *q = bi_new(), *r = bi_new();
                bi_divmod(a, b, q, r);
                bi_free(a); bi_free(b); bi_free(q);
                PUSH(r); pc++; break;
            }
            case OP_LT: {
                NEED(2);
                BigInt *b = stack[--sp], *a = stack[--sp];
                int c = bi_cmp(a, b);
                bi_free(a); bi_free(b);
                PUSH(bi_from_i64(c < 0 ? 1 : 0)); pc++; break;
            }
            case OP_EQ: {
                NEED(2);
                BigInt *b = stack[--sp], *a = stack[--sp];
                int c = bi_cmp(a, b);
                bi_free(a); bi_free(b);
                PUSH(bi_from_i64(c == 0 ? 1 : 0)); pc++; break;
            }
            case OP_DUP: {
                NEED(1);
                PUSH(bi_copy(stack[sp-1])); pc++; break;
            }
            case OP_SWAP: {
                NEED(2);
                BigInt *t = stack[sp-1]; stack[sp-1] = stack[sp-2]; stack[sp-2] = t;
                pc++; break;
            }
            case OP_OVER: {
                NEED(2);
                PUSH(bi_copy(stack[sp-2])); pc++; break;
            }
            case OP_DROP: {
                NEED(1);
                bi_free(stack[--sp]); pc++; break;
            }
            case OP_PRINT: {
                NEED(1);
                bi_print(stack[--sp]);
                putchar('\n');
                bi_free(stack[sp]);
                pc++; break;
            }
            case OP_JMP: {
                pc = find_label(in->label); break;
            }
            case OP_JZ: {
                NEED(1);
                BigInt *v = stack[--sp];
                int zero = (v->sign == 0);
                bi_free(v);
                if (zero) pc = find_label(in->label);
                else pc++;
                break;
            }
            case OP_CALL: {
                if (csp >= 1000) { printf("ERR call depth\n"); goto done; }
                if (csp == call_cap) { call_cap = call_cap ? call_cap * 2 : 16; callstack = realloc(callstack, call_cap * sizeof(int)); }
                callstack[csp++] = pc + 1;
                pc = find_label(in->label);
                break;
            }
            case OP_RET: {
                if (csp == 0) { printf("ERR return without call\n"); goto done; }
                pc = callstack[--csp];
                break;
            }
            case OP_HALT: goto done;
        }
    }

done:
    /* cleanup */
    while (sp > 0) bi_free(stack[--sp]);
    free(stack);
    free(callstack);
    for (int i = 0; i < prog_len; i++) {
        if (prog[i].label) free(prog[i].label);
        if (prog[i].num) bi_free(prog[i].num);
    }
    free(prog);
    for (int i = 0; i < label_len; i++) free(labels[i].name);
    free(labels);
    return 0;
}
