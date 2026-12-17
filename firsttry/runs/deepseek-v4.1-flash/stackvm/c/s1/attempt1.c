#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>

/* ---------- Unbounded integer arithmetic ---------- */

typedef struct {
    int sign;      /* 1, -1, or 0 */
    int len;       /* number of limbs */
    int cap;
    uint32_t *d;   /* little-endian base 2^32 */
} BigInt;

static void bi_init(BigInt *a) {
    a->sign = 0;
    a->len = 0;
    a->cap = 0;
    a->d = NULL;
}

static void bi_free(BigInt *a) {
    free(a->d);
    a->d = NULL;
    a->len = a->cap = 0;
    a->sign = 0;
}

static void bi_reserve(BigInt *a, int cap) {
    if (cap > a->cap) {
        a->d = realloc(a->d, sizeof(uint32_t) * cap);
        a->cap = cap;
    }
}

static void bi_trim(BigInt *a) {
    while (a->len > 0 && a->d[a->len - 1] == 0) a->len--;
    if (a->len == 0) a->sign = 0;
}

static void bi_copy(BigInt *dst, const BigInt *src) {
    bi_reserve(dst, src->len > 0 ? src->len : 1);
    if (src->len > 0) memcpy(dst->d, src->d, sizeof(uint32_t) * src->len);
    dst->len = src->len;
    dst->sign = src->sign;
}

static int bi_cmp_abs(const BigInt *a, const BigInt *b) {
    if (a->len != b->len) return a->len < b->len ? -1 : 1;
    for (int i = a->len - 1; i >= 0; i--) {
        if (a->d[i] != b->d[i]) return a->d[i] < b->d[i] ? -1 : 1;
    }
    return 0;
}

static void bi_add_abs(BigInt *r, const BigInt *a, const BigInt *b) {
    int n = a->len > b->len ? a->len : b->len;
    bi_reserve(r, n + 1);
    uint64_t carry = 0;
    for (int i = 0; i < n; i++) {
        uint64_t s = carry;
        if (i < a->len) s += a->d[i];
        if (i < b->len) s += b->d[i];
        r->d[i] = (uint32_t)(s & 0xffffffffu);
        carry = s >> 32;
    }
    r->len = n;
    if (carry) { r->d[n] = (uint32_t)carry; r->len = n + 1; }
}

/* r = a - b, requires |a| >= |b| */
static void bi_sub_abs(BigInt *r, const BigInt *a, const BigInt *b) {
    bi_reserve(r, a->len > 0 ? a->len : 1);
    int64_t borrow = 0;
    for (int i = 0; i < a->len; i++) {
        int64_t s = (int64_t)a->d[i] - borrow - (i < b->len ? (int64_t)b->d[i] : 0);
        if (s < 0) { s += ((int64_t)1 << 32); borrow = 1; }
        else borrow = 0;
        r->d[i] = (uint32_t)s;
    }
    r->len = a->len;
    bi_trim(r);
}

static void bi_add(BigInt *r, const BigInt *a, const BigInt *b) {
    BigInt tmp; bi_init(&tmp);
    if (a->sign == 0) { bi_copy(&tmp, b); }
    else if (b->sign == 0) { bi_copy(&tmp, a); }
    else if (a->sign == b->sign) {
        bi_add_abs(&tmp, a, b);
        tmp.sign = a->sign;
    } else {
        int c = bi_cmp_abs(a, b);
        if (c == 0) { tmp.sign = 0; tmp.len = 0; }
        else if (c > 0) { bi_sub_abs(&tmp, a, b); tmp.sign = a->sign; }
        else { bi_sub_abs(&tmp, b, a); tmp.sign = b->sign; }
    }
    bi_free(r);
    *r = tmp;
}

static void bi_neg(BigInt *r, const BigInt *a) {
    bi_copy(r, a);
    if (r->sign != 0) r->sign = -r->sign;
}

static void bi_sub(BigInt *r, const BigInt *a, const BigInt *b) {
    BigInt nb; bi_init(&nb);
    bi_neg(&nb, b);
    bi_add(r, a, &nb);
    bi_free(&nb);
}

static void bi_mul(BigInt *r, const BigInt *a, const BigInt *b) {
    if (a->sign == 0 || b->sign == 0) {
        bi_free(r);
        bi_init(r);
        return;
    }
    BigInt tmp; bi_init(&tmp);
    int n = a->len + b->len;
    bi_reserve(&tmp, n);
    memset(tmp.d, 0, sizeof(uint32_t) * n);
    for (int i = 0; i < a->len; i++) {
        uint64_t carry = 0;
        for (int j = 0; j < b->len; j++) {
            uint64_t cur = (uint64_t)a->d[i] * b->d[j] + tmp.d[i + j] + carry;
            tmp.d[i + j] = (uint32_t)(cur & 0xffffffffu);
            carry = cur >> 32;
        }
        int k = i + b->len;
        while (carry) {
            uint64_t cur = (uint64_t)tmp.d[k] + carry;
            tmp.d[k] = (uint32_t)(cur & 0xffffffffu);
            carry = cur >> 32;
            k++;
        }
    }
    tmp.len = n;
    bi_trim(&tmp);
    tmp.sign = a->sign * b->sign;
    bi_free(r);
    *r = tmp;
}

/* long division of |a| by |b|, b != 0 */
static void bi_divmod_abs(BigInt *q, BigInt *rem, const BigInt *a, const BigInt *b) {
    if (a->len == 0) {
        bi_free(q); bi_init(q);
        bi_free(rem); bi_init(rem);
        return;
    }
    BigInt Q; bi_init(&Q);
    BigInt R; bi_init(&R);
    bi_reserve(&Q, a->len);
    memset(Q.d, 0, sizeof(uint32_t) * a->len);
    Q.len = a->len;

    for (int i = a->len * 32 - 1; i >= 0; i--) {
        /* R = R << 1 */
        int newlen = R.len + 1;
        bi_reserve(&R, newlen);
        uint32_t carry = 0;
        for (int j = 0; j < R.len; j++) {
            uint32_t nc = R.d[j] >> 31;
            R.d[j] = (R.d[j] << 1) | carry;
            carry = nc;
        }
        if (carry) { R.d[R.len] = carry; R.len++; }
        /* set bit i of a into R */
        uint32_t bit = (a->d[i / 32] >> (i % 32)) & 1u;
        if (bit) {
            if (R.len == 0) { R.len = 1; R.d[0] = 1; }
            else R.d[0] |= 1u;
        }
        bi_trim(&R);
        if (bi_cmp_abs(&R, b) >= 0) {
            BigInt tmp; bi_init(&tmp);
            bi_sub_abs(&tmp, &R, b);
            bi_free(&R);
            R = tmp;
            Q.d[i / 32] |= (1u << (i % 32));
        }
    }
    bi_trim(&Q);
    bi_free(q); *q = Q;
    bi_free(rem); *rem = R;
}

/* truncated toward zero */
static void bi_div(BigInt *q, const BigInt *a, const BigInt *b) {
    BigInt Q, R;
    bi_init(&Q); bi_init(&R);
    bi_divmod_abs(&Q, &R, a, b);
    if (Q.len > 0) Q.sign = a->sign * b->sign;
    bi_free(q); *q = Q;
    bi_free(&R);
}

/* remainder with sign of a */
static void bi_mod(BigInt *r, const BigInt *a, const BigInt *b) {
    BigInt Q, R;
    bi_init(&Q); bi_init(&R);
    bi_divmod_abs(&Q, &R, a, b);
    if (R.len > 0) R.sign = a->sign;
    bi_free(r); *r = R;
    bi_free(&Q);
}

static int bi_cmp(const BigInt *a, const BigInt *b) {
    if (a->sign != b->sign) return a->sign < b->sign ? -1 : 1;
    if (a->sign == 0) return 0;
    int c = bi_cmp_abs(a, b);
    return a->sign > 0 ? c : -c;
}

static int bi_is_zero(const BigInt *a) { return a->sign == 0; }

static void bi_from_str(BigInt *a, const char *s) {
    bi_free(a);
    bi_init(a);
    int neg = 0;
    if (*s == '-') { neg = 1; s++; }
    /* parse decimal into limbs */
    int n = (int)strlen(s);
    if (n == 0) return;
    /* result = 0, then result = result*10 + digit */
    BigInt res; bi_init(&res);
    for (int i = 0; i < n; i++) {
        /* res *= 10 */
        uint64_t carry = 0;
        for (int j = 0; j < res.len; j++) {
            uint64_t cur = (uint64_t)res.d[j] * 10 + carry;
            res.d[j] = (uint32_t)(cur & 0xffffffffu);
            carry = cur >> 32;
        }
        if (carry) {
            bi_reserve(&res, res.len + 1);
            res.d[res.len] = (uint32_t)carry;
            res.len++;
        }
        /* res += digit */
        uint32_t digit = (uint32_t)(s[i] - '0');
        if (digit) {
            if (res.len == 0) { res.len = 1; res.d[0] = digit; }
            else {
                uint64_t cur = (uint64_t)res.d[0] + digit;
                res.d[0] = (uint32_t)(cur & 0xffffffffu);
                uint64_t c2 = cur >> 32;
                int k = 1;
                while (c2) {
                    if (k >= res.len) { bi_reserve(&res, k + 1); res.len = k + 1; res.d[k] = 0; }
                    uint64_t cur2 = (uint64_t)res.d[k] + c2;
                    res.d[k] = (uint32_t)(cur2 & 0xffffffffu);
                    c2 = cur2 >> 32;
                    k++;
                }
            }
        }
    }
    bi_trim(&res);
    if (res.len > 0) res.sign = neg ? -1 : 1;
    *a = res;
}

static void bi_print(const BigInt *a) {
    if (a->sign == 0) { putchar('0'); return; }
    if (a->sign < 0) putchar('-');
    /* convert to decimal */
    BigInt tmp; bi_init(&tmp);
    bi_copy(&tmp, a);
    tmp.sign = 1;
    int cap = 16, len = 0;
    char *buf = malloc(cap);
    BigInt ten; bi_init(&ten);
    ten.len = 1; ten.cap = 1; ten.d = malloc(sizeof(uint32_t)); ten.d[0] = 10; ten.sign = 1;
    BigInt q, r;
    bi_init(&q); bi_init(&r);
    while (!bi_is_zero(&tmp)) {
        bi_divmod_abs(&q, &r, &tmp, &ten);
        if (len >= cap) { cap *= 2; buf = realloc(buf, cap); }
        buf[len++] = (char)('0' + (r.len > 0 ? r.d[0] : 0));
        bi_free(&tmp);
        tmp = q;
        bi_init(&q);
        bi_free(&r);
        bi_init(&r);
    }
    if (len == 0) buf[len++] = '0';
    for (int i = len - 1; i >= 0; i--) putchar(buf[i]);
    free(buf);
    bi_free(&tmp);
    bi_free(&ten);
    bi_free(&q);
    bi_free(&r);
}

/* ---------- Instruction representation ---------- */

typedef enum {
    OP_PUSH, OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_MOD, OP_LT, OP_EQ,
    OP_DUP, OP_SWAP, OP_OVER, OP_DROP, OP_PRINT,
    OP_JMP, OP_JZ, OP_CALL, OP_RET, OP_HALT
} Opcode;

typedef struct {
    Opcode op;
    char *label;   /* for jmp/jz/call: label name; for push: NULL */
    BigInt pushval;
    int target;    /* resolved instruction index */
} Instr;

/* ---------- Program storage ---------- */

static Instr *instrs = NULL;
static int ninstr = 0, capinstr = 0;

static char **labels = NULL;
static int *label_pos = NULL;
static int nlabels = 0, caplabels = 0;

static int add_label(const char *name, int pos) {
    if (nlabels >= caplabels) {
        caplabels = caplabels ? caplabels * 2 : 16;
        labels = realloc(labels, sizeof(char *) * caplabels);
        label_pos = realloc(label_pos, sizeof(int) * caplabels);
    }
    labels[nlabels] = strdup(name);
    label_pos[nlabels] = pos;
    return nlabels++;
}

static int find_label(const char *name) {
    for (int i = 0; i < nlabels; i++)
        if (strcmp(labels[i], name) == 0) return i;
    return -1;
}

static void add_instr(Instr ins) {
    if (ninstr >= capinstr) {
        capinstr = capinstr ? capinstr * 2 : 64;
        instrs = realloc(instrs, sizeof(Instr) * capinstr);
    }
    instrs[ninstr++] = ins;
}

/* ---------- Lexing / parsing ---------- */

static int is_valid_label_char(int c, int first) {
    if (first) return isalpha(c) || c == '_';
    return isalnum(c) || c == '_';
}

static int parse_label_def(const char *line, char *name_out) {
    /* line already trimmed. Check if it's "name:" */
    int n = (int)strlen(line);
    if (n < 2 || line[n - 1] != ':') return 0;
    if (!is_valid_label_char((unsigned char)line[0], 1)) return 0;
    for (int i = 1; i < n - 1; i++)
        if (!is_valid_label_char((unsigned char)line[i], 0)) return 0;
    memcpy(name_out, line, n - 1);
    name_out[n - 1] = 0;
    return 1;
}

static char *trim(char *s) {
    while (*s && isspace((unsigned char)*s)) s++;
    char *e = s + strlen(s);
    while (e > s && isspace((unsigned char)e[-1])) e--;
    *e = 0;
    return s;
}

/* returns 1 on success */
static int parse_push_operand(const char *s, BigInt *out) {
    if (!*s) return 0;
    const char *p = s;
    if (*p == '-') p++;
    if (!*p) return 0;
    for (const char *q = p; *q; q++)
        if (!isdigit((unsigned char)*q)) return 0;
    bi_from_str(out, s);
    return 1;
}

/* Tokenize a line into up to max tokens */
static int tokenize(char *line, char **toks, int max) {
    int n = 0;
    char *p = line;
    while (*p) {
        while (*p && isspace((unsigned char)*p)) p++;
        if (!*p) break;
        if (n >= max) return -1;
        toks[n++] = p;
        while (*p && !isspace((unsigned char)*p)) p++;
        if (*p) { *p = 0; p++; }
    }
    return n;
}

/* ---------- Error reporting ---------- */

static int had_error = 0;

static void report_error(const char *msg) {
    printf("%s\n", msg);
    had_error = 1;
}

/* ---------- Main ---------- */

int main(void) {
    /* Read all of stdin */
    size_t cap = 65536, len = 0;
    char *buf = malloc(cap);
    size_t r;
    while ((r = fread(buf + len, 1, cap - len, stdin)) > 0) {
        len += r;
        if (len == cap) { cap *= 2; buf = realloc(buf, cap); }
    }
    buf = realloc(buf, len + 1);
    buf[len] = 0;

    /* Split into lines */
    char **lines = NULL;
    int nlines = 0, caplines = 0;
    char *p = buf;
    while (*p) {
        char *e = p;
        while (*e && *e != '\n') e++;
        if (nlines >= caplines) {
            caplines = caplines ? caplines * 2 : 64;
            lines = realloc(lines, sizeof(char *) * caplines);
        }
        lines[nlines++] = p;
        if (*e == '\n') { *e = 0; p = e + 1; }
        else break;
    }

    /* Process lines: strip comments, trim, skip empty */
    for (int i = 0; i < nlines; i++) {
        char *line = lines[i];
        char *hash = strchr(line, '#');
        if (hash) *hash = 0;
        line = trim(line);
        if (!*line) continue;

        char label_name[256];
        if (parse_label_def(line, label_name)) {
            /* label def */
            if (find_label(label_name) >= 0) {
                report_error("ERR duplicate label");
                /* continue scanning to catch duplicate? Task says first problem:
                   duplicate label checked first for whole program. We can just
                   report once and stop. But spec says "on the first problem".
                   We'll report and exit. */
                goto done;
            }
            add_label(label_name, ninstr);
            continue;
        }

        /* instruction */
        char *toks[8];
        int nt = tokenize(line, toks, 8);
        if (nt <= 0) continue;

        Instr ins;
        memset(&ins, 0, sizeof(ins));
        bi_init(&ins.pushval);
        ins.label = NULL;
        ins.target = -1;

        const char *op = toks[0];
        if (strcmp(op, "push") == 0) {
            if (nt != 2) { report_error("ERR bad instruction"); goto done; }
            if (!parse_push_operand(toks[1], &ins.pushval)) {
                report_error("ERR bad instruction");
                goto done;
            }
            ins.op = OP_PUSH;
        } else if (strcmp(op, "add") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_ADD;
        } else if (strcmp(op, "sub") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_SUB;
        } else if (strcmp(op, "mul") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_MUL;
        } else if (strcmp(op, "div") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_DIV;
        } else if (strcmp(op, "mod") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_MOD;
        } else if (strcmp(op, "lt") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_LT;
        } else if (strcmp(op, "eq") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_EQ;
        } else if (strcmp(op, "dup") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_DUP;
        } else if (strcmp(op, "swap") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_SWAP;
        } else if (strcmp(op, "over") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_OVER;
        } else if (strcmp(op, "drop") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_DROP;
        } else if (strcmp(op, "print") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_PRINT;
        } else if (strcmp(op, "jmp") == 0) {
            if (nt != 2) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_JMP;
            ins.label = strdup(toks[1]);
        } else if (strcmp(op, "jz") == 0) {
            if (nt != 2) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_JZ;
            ins.label = strdup(toks[1]);
        } else if (strcmp(op, "call") == 0) {
            if (nt != 2) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_CALL;
            ins.label = strdup(toks[1]);
        } else if (strcmp(op, "ret") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_RET;
        } else if (strcmp(op, "halt") == 0) {
            if (nt != 1) { report_error("ERR bad instruction"); goto done; }
            ins.op = OP_HALT;
        } else {
            report_error("ERR bad instruction");
            goto done;
        }

        add_instr(ins);
    }

    /* Resolve labels */
    for (int i = 0; i < ninstr; i++) {
        if (instrs[i].label) {
            int li = find_label(instrs[i].label);
            if (li < 0) {
                report_error("ERR unknown label");
                goto done;
            }
            instrs[i].target = label_pos[li];
        }
    }

    /* Execute */
    {
        /* value stack */
        int vcap = 1024, vtop = 0;
        BigInt *vstack = malloc(sizeof(BigInt) * vcap);
        for (int i = 0; i < vcap; i++) bi_init(&vstack[i]);

        /* call stack */
        int ccap = 1024, ctop = 0;
        int *cstack = malloc(sizeof(int) * ccap);

        int pc = 0;
        long steps = 0;

        #define PUSH_VAL(val) do { \
            if (vtop >= vcap) { \
                int nc = vcap * 2; \
                vstack = realloc(vstack, sizeof(BigInt) * nc); \
                for (int _i = vcap; _i < nc; _i++) bi_init(&vstack[_i]); \
                vcap = nc; \
            } \
            vstack[vtop++] = (val); \
        } while (0)

        while (pc >= 0 && pc < ninstr) {
            if (++steps > 100000) {
                report_error("ERR step limit");
                break;
            }
            Instr *ins = &instrs[pc];
            int next = pc + 1;
            switch (ins->op) {
                case OP_PUSH: {
                    BigInt v; bi_init(&v);
                    bi_copy(&v, &ins->pushval);
                    PUSH_VAL(v);
                    break;
                }
                case OP_ADD: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt a = vstack[vtop - 2];
                    BigInt b = vstack[vtop - 1];
                    vtop -= 2;
                    BigInt r; bi_init(&r);
                    bi_add(&r, &a, &b);
                    bi_free(&a); bi_free(&b);
                    PUSH_VAL(r);
                    break;
                }
                case OP_SUB: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt a = vstack[vtop - 2];
                    BigInt b = vstack[vtop - 1];
                    vtop -= 2;
                    BigInt r; bi_init(&r);
                    bi_sub(&r, &a, &b);
                    bi_free(&a); bi_free(&b);
                    PUSH_VAL(r);
                    break;
                }
                case OP_MUL: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt a = vstack[vtop - 2];
                    BigInt b = vstack[vtop - 1];
                    vtop -= 2;
                    BigInt r; bi_init(&r);
                    bi_mul(&r, &a, &b);
                    bi_free(&a); bi_free(&b);
                    PUSH_VAL(r);
                    break;
                }
                case OP_DIV: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt a = vstack[vtop - 2];
                    BigInt b = vstack[vtop - 1];
                    if (bi_is_zero(&b)) {
                        bi_free(&a); bi_free(&b);
                        report_error("ERR division by zero");
                        goto exec_done;
                    }
                    vtop -= 2;
                    BigInt r; bi_init(&r);
                    bi_div(&r, &a, &b);
                    bi_free(&a); bi_free(&b);
                    PUSH_VAL(r);
                    break;
                }
                case OP_MOD: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt a = vstack[vtop - 2];
                    BigInt b = vstack[vtop - 1];
                    if (bi_is_zero(&b)) {
                        bi_free(&a); bi_free(&b);
                        report_error("ERR division by zero");
                        goto exec_done;
                    }
                    vtop -= 2;
                    BigInt r; bi_init(&r);
                    bi_mod(&r, &a, &b);
                    bi_free(&a); bi_free(&b);
                    PUSH_VAL(r);
                    break;
                }
                case OP_LT: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt a = vstack[vtop - 2];
                    BigInt b = vstack[vtop - 1];
                    vtop -= 2;
                    int c = bi_cmp(&a, &b);
                    bi_free(&a); bi_free(&b);
                    BigInt r; bi_init(&r);
                    if (c < 0) { r.sign = 1; r.len = 1; r.cap = 1; r.d = malloc(4); r.d[0] = 1; }
                    PUSH_VAL(r);
                    break;
                }
                case OP_EQ: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt a = vstack[vtop - 2];
                    BigInt b = vstack[vtop - 1];
                    vtop -= 2;
                    int c = bi_cmp(&a, &b);
                    bi_free(&a); bi_free(&b);
                    BigInt r; bi_init(&r);
                    if (c == 0) { r.sign = 1; r.len = 1; r.cap = 1; r.d = malloc(4); r.d[0] = 1; }
                    PUSH_VAL(r);
                    break;
                }
                case OP_DUP: {
                    if (vtop < 1) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt v; bi_init(&v);
                    bi_copy(&v, &vstack[vtop - 1]);
                    PUSH_VAL(v);
                    break;
                }
                case OP_SWAP: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt t = vstack[vtop - 1];
                    vstack[vtop - 1] = vstack[vtop - 2];
                    vstack[vtop - 2] = t;
                    break;
                }
                case OP_OVER: {
                    if (vtop < 2) { report_error("ERR stack underflow"); goto exec_done; }
                    BigInt v; bi_init(&v);
                    bi_copy(&v, &vstack[vtop - 2]);
                    PUSH_VAL(v);
                    break;
                }
                case OP_DROP: {
                    if (vtop < 1) { report_error("ERR stack underflow"); goto exec_done; }
                    vtop--;
                    bi_free(&vstack[vtop]);
                    bi_init(&vstack[vtop]);
                    break;
                }
                case OP_PRINT: {
                    if (vtop < 1) { report_error("ERR stack underflow"); goto exec_done; }
                    vtop--;
                    bi_print(&vstack[vtop]);
                    putchar('\n');
                    bi_free(&vstack[vtop]);
                    bi_init(&vstack[vtop]);
                    break;
                }
                case OP_JMP: {
                    next = ins->target;
                    break;
                }
                case OP_JZ: {
                    if (vtop < 1) { report_error("ERR stack underflow"); goto exec_done; }
                    vtop--;
                    int z = bi_is_zero(&vstack[vtop]);
                    bi_free(&vstack[vtop]);
                    bi_init(&vstack[vtop]);
                    if (z) next = ins->target;
                    break;
                }
                case OP_CALL: {
                    if (ctop >= 1000) { report_error("ERR call depth"); goto exec_done; }
                    if (ctop >= ccap) {
                        ccap *= 2;
                        cstack = realloc(cstack, sizeof(int) * ccap);
                    }
                    cstack[ctop++] = pc + 1;
                    next = ins->target;
                    break;
                }
                case OP_RET: {
                    if (ctop == 0) { report_error("ERR return without call"); goto exec_done; }
                    next = cstack[--ctop];
                    break;
                }
                case OP_HALT: {
                    next = ninstr;
                    break;
                }
            }
            pc = next;
        }

        exec_done:
        /* cleanup stacks */
        for (int i = 0; i < vtop; i++) bi_free(&vstack[i]);
        for (int i = vtop; i < vcap; i++) bi_free(&vstack[i]);
        free(vstack);
        free(cstack);
    }

done:
    return 0;
}
