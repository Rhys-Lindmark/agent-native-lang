#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stddef.h>

typedef struct {
    char *data;
    size_t len;
    size_t cap;
} Buf;

static void buf_init(Buf *b) { b->data = NULL; b->len = 0; b->cap = 0; }
static void buf_free(Buf *b) { free(b->data); b->data = NULL; b->len = b->cap = 0; }

static void buf_reserve(Buf *b, size_t extra) {
    if (b->len + extra + 1 > b->cap) {
        size_t nc = b->cap ? b->cap : 64;
        while (nc < b->len + extra + 1) nc *= 2;
        b->data = realloc(b->data, nc);
        if (!b->data) { fprintf(stderr, "oom\n"); exit(1); }
        b->cap = nc;
    }
}

static void buf_putc(Buf *b, char c) {
    buf_reserve(b, 1);
    b->data[b->len++] = c;
    b->data[b->len] = 0;
}

static void buf_puts(Buf *b, const char *s) {
    size_t n = strlen(s);
    buf_reserve(b, n);
    memcpy(b->data + b->len, s, n);
    b->len += n;
    b->data[b->len] = 0;
}

static void buf_putn(Buf *b, const char *s, size_t n) {
    buf_reserve(b, n);
    memcpy(b->data + b->len, s, n);
    b->len += n;
    b->data[b->len] = 0;
}

/* UTF-8 encoding of a code point (assumes valid range) */
static void buf_put_utf8(Buf *b, uint32_t cp) {
    char tmp[4];
    if (cp < 0x80) {
        tmp[0] = (char)cp;
        buf_putn(b, tmp, 1);
    } else if (cp < 0x800) {
        tmp[0] = (char)(0xC0 | (cp >> 6));
        tmp[1] = (char)(0x80 | (cp & 0x3F));
        buf_putn(b, tmp, 2);
    } else if (cp < 0x10000) {
        tmp[0] = (char)(0xE0 | (cp >> 12));
        tmp[1] = (char)(0x80 | ((cp >> 6) & 0x3F));
        tmp[2] = (char)(0x80 | (cp & 0x3F));
        buf_putn(b, tmp, 3);
    } else {
        tmp[0] = (char)(0xF0 | (cp >> 18));
        tmp[1] = (char)(0x80 | ((cp >> 12) & 0x3F));
        tmp[2] = (char)(0x80 | ((cp >> 6) & 0x3F));
        tmp[3] = (char)(0x80 | (cp & 0x3F));
        buf_putn(b, tmp, 4);
    }
}

/* ---------- JSON value representation ---------- */

typedef enum { J_NULL, J_BOOL, J_NUM, J_STR, J_ARR, J_OBJ } JType;

typedef struct JVal JVal;

typedef struct {
    char *key;       /* decoded key, UTF-8 */
    size_t keylen;
    uint16_t *key16; /* UTF-16 units for sorting */
    size_t key16len;
    JVal *val;
} JMember;

struct JVal {
    JType type;
    /* bool */
    int bval;
    /* number: raw text */
    char *numtext;
    size_t numlen;
    /* string: decoded code points stored as UTF-8 bytes, plus list of
       "units" for re-encoding. We'll store decoded as sequence of code points
       (uint32_t) so that unpaired surrogates can be preserved. */
    uint32_t *str;  /* code points; surrogates may appear unpaired */
    size_t strlen_;
    /* array */
    JVal **items;
    size_t nitems;
    /* object */
    JMember *members;
    size_t nmembers;
};

static JVal *jnew(JType t) {
    JVal *v = calloc(1, sizeof(JVal));
    if (!v) { fprintf(stderr, "oom\n"); exit(1); }
    v->type = t;
    return v;
}

static void jfree(JVal *v) {
    if (!v) return;
    switch (v->type) {
    case J_NUM: free(v->numtext); break;
    case J_STR: free(v->str); break;
    case J_ARR:
        for (size_t i = 0; i < v->nitems; i++) jfree(v->items[i]);
        free(v->items);
        break;
    case J_OBJ:
        for (size_t i = 0; i < v->nmembers; i++) {
            free(v->members[i].key);
            free(v->members[i].key16);
            jfree(v->members[i].val);
        }
        free(v->members);
        break;
    default: break;
    }
    free(v);
}

/* ---------- Parser ---------- */

typedef struct {
    const char *s;
    size_t len;
    size_t pos;
} Parser;

static void skip_ws(Parser *p) {
    while (p->pos < p->len) {
        char c = p->s[p->pos];
        if (c == ' ' || c == '\t' || c == '\r' || c == '\n') p->pos++;
        else break;
    }
}

static int parse_value(Parser *p, JVal **out);

/* Parse a JSON string starting at p->pos (which points at '"').
   Decodes escapes into a sequence of code points (uint32_t).
   Returns 0 on success, -1 on error. */
static int parse_string(Parser *p, uint32_t **out_str, size_t *out_len) {
    if (p->pos >= p->len || p->s[p->pos] != '"') return -1;
    p->pos++;
    size_t cap = 16, n = 0;
    uint32_t *arr = malloc(cap * sizeof(uint32_t));
    if (!arr) { fprintf(stderr, "oom\n"); exit(1); }
    while (1) {
        if (p->pos >= p->len) { free(arr); return -1; }
        unsigned char c = (unsigned char)p->s[p->pos];
        if (c == '"') { p->pos++; break; }
        if (c < 0x20) { free(arr); return -1; } /* raw control char */
        if (c == '\\') {
            p->pos++;
            if (p->pos >= p->len) { free(arr); return -1; }
            char e = p->s[p->pos++];
            uint32_t cp = 0;
            switch (e) {
            case '"': cp = '"'; break;
            case '\\': cp = '\\'; break;
            case '/': cp = '/'; break;
            case 'b': cp = '\b'; break;
            case 'f': cp = '\f'; break;
            case 'n': cp = '\n'; break;
            case 'r': cp = '\r'; break;
            case 't': cp = '\t'; break;
            case 'u': {
                if (p->pos + 4 > p->len) { free(arr); return -1; }
                unsigned int u = 0;
                for (int i = 0; i < 4; i++) {
                    char h = p->s[p->pos++];
                    u <<= 4;
                    if (h >= '0' && h <= '9') u |= (unsigned)(h - '0');
                    else if (h >= 'a' && h <= 'f') u |= (unsigned)(h - 'a' + 10);
                    else if (h >= 'A' && h <= 'F') u |= (unsigned)(h - 'A' + 10);
                    else { free(arr); return -1; }
                }
                cp = u;
                /* check for surrogate pair */
                if (cp >= 0xD800 && cp <= 0xDBFF) {
                    /* look for \uXXXX low surrogate */
                    if (p->pos + 6 <= p->len && p->s[p->pos] == '\\' && p->s[p->pos+1] == 'u') {
                        size_t save = p->pos;
                        p->pos += 2;
                        unsigned int u2 = 0;
                        int ok = 1;
                        for (int i = 0; i < 4; i++) {
                            char h = p->s[p->pos++];
                            u2 <<= 4;
                            if (h >= '0' && h <= '9') u2 |= (unsigned)(h - '0');
                            else if (h >= 'a' && h <= 'f') u2 |= (unsigned)(h - 'a' + 10);
                            else if (h >= 'A' && h <= 'F') u2 |= (unsigned)(h - 'A' + 10);
                            else { ok = 0; break; }
                        }
                        if (ok && u2 >= 0xDC00 && u2 <= 0xDFFF) {
                            cp = 0x10000 + ((cp - 0xD800) << 10) + (u2 - 0xDC00);
                        } else {
                            /* not a valid pair; treat high surrogate as unpaired */
                            p->pos = save;
                            /* cp stays as high surrogate */
                        }
                    }
                    /* else: unpaired high surrogate, keep as-is */
                }
                /* Note: unpaired low surrogates also kept as-is */
                break;
            }
            default:
                free(arr); return -1; /* unknown escape */
            }
            if (n == cap) {
                cap *= 2;
                arr = realloc(arr, cap * sizeof(uint32_t));
                if (!arr) { fprintf(stderr, "oom\n"); exit(1); }
            }
            arr[n++] = cp;
        } else {
            /* regular UTF-8 character: decode */
            uint32_t cp = 0;
            int extra = 0;
            if (c < 0x80) { cp = c; extra = 0; }
            else if ((c & 0xE0) == 0xC0) { cp = c & 0x1F; extra = 1; }
            else if ((c & 0xF0) == 0xE0) { cp = c & 0x0F; extra = 2; }
            else if ((c & 0xF8) == 0xF0) { cp = c & 0x07; extra = 3; }
            else { free(arr); return -1; }
            p->pos++;
            for (int i = 0; i < extra; i++) {
                if (p->pos >= p->len) { free(arr); return -1; }
                unsigned char cc = (unsigned char)p->s[p->pos];
                if ((cc & 0xC0) != 0x80) { free(arr); return -1; }
                cp = (cp << 6) | (cc & 0x3F);
                p->pos++;
            }
            /* validate range */
            if (extra == 1 && cp < 0x80) { free(arr); return -1; }
            if (extra == 2 && cp < 0x800) { free(arr); return -1; }
            if (extra == 3 && cp < 0x10000) { free(arr); return -1; }
            if (cp > 0x10FFFF) { free(arr); return -1; }
            if (cp >= 0xD800 && cp <= 0xDFFF) { free(arr); return -1; } /* raw surrogate in UTF-8 invalid */
            if (n == cap) {
                cap *= 2;
                arr = realloc(arr, cap * sizeof(uint32_t));
                if (!arr) { fprintf(stderr, "oom\n"); exit(1); }
            }
            arr[n++] = cp;
        }
    }
    *out_str = arr;
    *out_len = n;
    return 0;
}

/* Parse number: JSON grammar. Returns 0 on success, -1 on error. */
static int parse_number(Parser *p, char **out_text, size_t *out_len) {
    size_t start = p->pos;
    if (p->pos < p->len && p->s[p->pos] == '-') p->pos++;
    if (p->pos >= p->len) return -1;
    char c = p->s[p->pos];
    if (c == '0') {
        p->pos++;
    } else if (c >= '1' && c <= '9') {
        p->pos++;
        while (p->pos < p->len && p->s[p->pos] >= '0' && p->s[p->pos] <= '9') p->pos++;
    } else {
        return -1;
    }
    if (p->pos < p->len && p->s[p->pos] == '.') {
        p->pos++;
        if (p->pos >= p->len || p->s[p->pos] < '0' || p->s[p->pos] > '9') return -1;
        while (p->pos < p->len && p->s[p->pos] >= '0' && p->s[p->pos] <= '9') p->pos++;
    }
    if (p->pos < p->len && (p->s[p->pos] == 'e' || p->s[p->pos] == 'E')) {
        p->pos++;
        if (p->pos < p->len && (p->s[p->pos] == '+' || p->s[p->pos] == '-')) p->pos++;
        if (p->pos >= p->len || p->s[p->pos] < '0' || p->s[p->pos] > '9') return -1;
        while (p->pos < p->len && p->s[p->pos] >= '0' && p->s[p->pos] <= '9') p->pos++;
    }
    size_t n = p->pos - start;
    char *t = malloc(n + 1);
    if (!t) { fprintf(stderr, "oom\n"); exit(1); }
    memcpy(t, p->s + start, n);
    t[n] = 0;
    *out_text = t;
    *out_len = n;
    return 0;
}

static int parse_value(Parser *p, JVal **out) {
    skip_ws(p);
    if (p->pos >= p->len) return -1;
    char c = p->s[p->pos];
    if (c == 'n') {
        if (p->pos + 4 <= p->len && memcmp(p->s + p->pos, "null", 4) == 0) {
            p->pos += 4;
            *out = jnew(J_NULL);
            return 0;
        }
        return -1;
    } else if (c == 't') {
        if (p->pos + 4 <= p->len && memcmp(p->s + p->pos, "true", 4) == 0) {
            p->pos += 4;
            JVal *v = jnew(J_BOOL);
            v->bval = 1;
            *out = v;
            return 0;
        }
        return -1;
    } else if (c == 'f') {
        if (p->pos + 5 <= p->len && memcmp(p->s + p->pos, "false", 5) == 0) {
            p->pos += 5;
            JVal *v = jnew(J_BOOL);
            v->bval = 0;
            *out = v;
            return 0;
        }
        return -1;
    } else if (c == '"') {
        uint32_t *s; size_t sl;
        if (parse_string(p, &s, &sl) != 0) return -1;
        JVal *v = jnew(J_STR);
        v->str = s;
        v->strlen_ = sl;
        *out = v;
        return 0;
    } else if (c == '[') {
        p->pos++;
        JVal *v = jnew(J_ARR);
        size_t cap = 4, n = 0;
        JVal **items = malloc(cap * sizeof(JVal*));
        if (!items) { fprintf(stderr, "oom\n"); exit(1); }
        skip_ws(p);
        if (p->pos < p->len && p->s[p->pos] == ']') {
            p->pos++;
            v->items = items;
            v->nitems = 0;
            *out = v;
            return 0;
        }
        while (1) {
            JVal *item;
            if (parse_value(p, &item) != 0) {
                for (size_t i = 0; i < n; i++) jfree(items[i]);
                free(items);
                jfree(v);
                return -1;
            }
            if (n == cap) {
                cap *= 2;
                items = realloc(items, cap * sizeof(JVal*));
                if (!items) { fprintf(stderr, "oom\n"); exit(1); }
            }
            items[n++] = item;
            skip_ws(p);
            if (p->pos >= p->len) {
                for (size_t i = 0; i < n; i++) jfree(items[i]);
                free(items);
                jfree(v);
                return -1;
            }
            if (p->s[p->pos] == ',') {
                p->pos++;
                skip_ws(p);
                if (p->pos < p->len && p->s[p->pos] == ']') {
                    /* trailing comma */
                    for (size_t i = 0; i < n; i++) jfree(items[i]);
                    free(items);
                    jfree(v);
                    return -1;
                }
                continue;
            } else if (p->s[p->pos] == ']') {
                p->pos++;
                break;
            } else {
                for (size_t i = 0; i < n; i++) jfree(items[i]);
                free(items);
                jfree(v);
                return -1;
            }
        }
        v->items = items;
        v->nitems = n;
        *out = v;
        return 0;
    } else if (c == '{') {
        p->pos++;
        JVal *v = jnew(J_OBJ);
        size_t cap = 4, n = 0;
        JMember *members = malloc(cap * sizeof(JMember));
        if (!members) { fprintf(stderr, "oom\n"); exit(1); }
        skip_ws(p);
        if (p->pos < p->len && p->s[p->pos] == '}') {
            p->pos++;
            v->members = members;
            v->nmembers = 0;
            *out = v;
            return 0;
        }
        while (1) {
            skip_ws(p);
            if (p->pos >= p->len || p->s[p->pos] != '"') {
                for (size_t i = 0; i < n; i++) {
                    free(members[i].key); free(members[i].key16); jfree(members[i].val);
                }
                free(members);
                jfree(v);
                return -1;
            }
            uint32_t *ks; size_t ksl;
            if (parse_string(p, &ks, &ksl) != 0) {
                for (size_t i = 0; i < n; i++) {
                    free(members[i].key); free(members[i].key16); jfree(members[i].val);
                }
                free(members);
                jfree(v);
                return -1;
            }
            /* Build UTF-8 key and UTF-16 units */
            Buf kb; buf_init(&kb);
            /* Build UTF-16 array (with surrogate pairs) */
            size_t u16cap = ksl + 1;
            uint16_t *u16 = malloc(u16cap * sizeof(uint16_t));
            if (!u16) { fprintf(stderr, "oom\n"); exit(1); }
            size_t u16n = 0;
            for (size_t i = 0; i < ksl; i++) {
                uint32_t cp = ks[i];
                if (cp >= 0x10000) {
                    cp -= 0x10000;
                    u16[u16n++] = (uint16_t)(0xD800 + (cp >> 10));
                    u16[u16n++] = (uint16_t)(0xDC00 + (cp & 0x3FF));
                } else {
                    u16[u16n++] = (uint16_t)cp;
                }
                buf_put_utf8(&kb, ks[i]);
            }
            free(ks);
            skip_ws(p);
            if (p->pos >= p->len || p->s[p->pos] != ':') {
                buf_free(&kb); free(u16);
                for (size_t i = 0; i < n; i++) {
                    free(members[i].key); free(members[i].key16); jfree(members[i].val);
                }
                free(members);
                jfree(v);
                return -1;
            }
            p->pos++;
            JVal *val;
            if (parse_value(p, &val) != 0) {
                buf_free(&kb); free(u16);
                for (size_t i = 0; i < n; i++) {
                    free(members[i].key); free(members[i].key16); jfree(members[i].val);
                }
                free(members);
                jfree(v);
                return -1;
            }
            /* Check for duplicate key: replace last */
            int found = -1;
            for (size_t i = 0; i < n; i++) {
                if (members[i].keylen == kb.len && memcmp(members[i].key, kb.data, kb.len) == 0) {
                    found = (int)i;
                    break;
                }
            }
            if (found >= 0) {
                free(members[found].key);
                free(members[found].key16);
                jfree(members[found].val);
                members[found].key = kb.data;
                members[found].keylen = kb.len;
                members[found].key16 = u16;
                members[found].key16len = u16n;
                members[found].val = val;
            } else {
                if (n == cap) {
                    cap *= 2;
                    members = realloc(members, cap * sizeof(JMember));
                    if (!members) { fprintf(stderr, "oom\n"); exit(1); }
                }
                members[n].key = kb.data;
                members[n].keylen = kb.len;
                members[n].key16 = u16;
                members[n].key16len = u16n;
                members[n].val = val;
                n++;
            }
            skip_ws(p);
            if (p->pos >= p->len) {
                for (size_t i = 0; i < n; i++) {
                    free(members[i].key); free(members[i].key16); jfree(members[i].val);
                }
                free(members);
                jfree(v);
                return -1;
            }
            if (p->s[p->pos] == ',') {
                p->pos++;
                skip_ws(p);
                if (p->pos < p->len && p->s[p->pos] == '}') {
                    for (size_t i = 0; i < n; i++) {
                        free(members[i].key); free(members[i].key16); jfree(members[i].val);
                    }
                    free(members);
                    jfree(v);
                    return -1;
                }
                continue;
            } else if (p->s[p->pos] == '}') {
                p->pos++;
                break;
            } else {
                for (size_t i = 0; i < n; i++) {
                    free(members[i].key); free(members[i].key16); jfree(members[i].val);
                }
                free(members);
                jfree(v);
                return -1;
            }
        }
        v->members = members;
        v->nmembers = n;
        *out = v;
        return 0;
    } else if (c == '-' || (c >= '0' && c <= '9')) {
        char *t; size_t tl;
        if (parse_number(p, &t, &tl) != 0) return -1;
        JVal *v = jnew(J_NUM);
        v->numtext = t;
        v->numlen = tl;
        *out = v;
        return 0;
    }
    return -1;
}

/* ---------- Output ---------- */

static int cmp_members(const void *a, const void *b) {
    const JMember *ma = (const JMember*)a;
    const JMember *mb = (const JMember*)b;
    size_t n = ma->key16len < mb->key16len ? ma->key16len : mb->key16len;
    for (size_t i = 0; i < n; i++) {
        if (ma->key16[i] < mb->key16[i]) return -1;
        if (ma->key16[i] > mb->key16[i]) return 1;
    }
    if (ma->key16len < mb->key16len) return -1;
    if (ma->key16len > mb->key16len) return 1;
    return 0;
}

static void output_indent(Buf *b, int level) {
    for (int i = 0; i < level; i++) buf_puts(b, "  ");
}

static void output_string(Buf *b, const uint32_t *s, size_t n) {
    buf_putc(b, '"');
    for (size_t i = 0; i < n; i++) {
        uint32_t cp = s[i];
        if (cp == '"') buf_puts(b, "\\\"");
        else if (cp == '\\') buf_puts(b, "\\\\");
        else if (cp == '\n') buf_puts(b, "\\n");
        else if (cp == '\t') buf_puts(b, "\\t");
        else if (cp == '\r') buf_puts(b, "\\r");
        else if (cp < 0x20 || (cp >= 0xD800 && cp <= 0xDFFF)) {
            char tmp[8];
            snprintf(tmp, sizeof(tmp), "\\u%04x", cp);
            buf_puts(b, tmp);
        } else {
            buf_put_utf8(b, cp);
        }
    }
    buf_putc(b, '"');
}

static void output_value(Buf *b, JVal *v, int level) {
    switch (v->type) {
    case J_NULL: buf_puts(b, "null"); break;
    case J_BOOL: buf_puts(b, v->bval ? "true" : "false"); break;
    case J_NUM: buf_putn(b, v->numtext, v->numlen); break;
    case J_STR: output_string(b, v->str, v->strlen_); break;
    case J_ARR:
        if (v->nitems == 0) { buf_puts(b, "[]"); break; }
        buf_puts(b, "[\n");
        for (size_t i = 0; i < v->nitems; i++) {
            output_indent(b, level + 1);
            output_value(b, v->items[i], level + 1);
            if (i + 1 < v->nitems) buf_putc(b, ',');
            buf_putc(b, '\n');
        }
        output_indent(b, level);
        buf_putc(b, ']');
        break;
    case J_OBJ:
        if (v->nmembers == 0) { buf_puts(b, "{}"); break; }
        qsort(v->members, v->nmembers, sizeof(JMember), cmp_members);
        buf_puts(b, "{\n");
        for (size_t i = 0; i < v->nmembers; i++) {
            output_indent(b, level + 1);
            output_string(b, v->members[i].key16 ? NULL : NULL, 0); /* placeholder */
            /* Actually output key from UTF-8 bytes: but we need code points.
               We stored key as UTF-8; better to decode back? Simpler: store
               original code points too. But we didn't. Let's re-decode UTF-8. */
            /* Hmm, we need to output the key string. We have key as UTF-8.
               We can output it directly with escaping. Let's write a helper. */
            /* Remove the placeholder call above (it's a no-op but wrong). */
            (void)0;
        }
        /* The above loop is broken; redo properly below. */
        break;
    default: break;
    }
}

/* The above output_value for objects is messy. Let's rewrite cleanly. */
/* We'll store decoded code points for keys too. Modify JMember to include
   uint32_t *keycp; size_t keycplen; Then output_string can use it. */

/* Since we already wrote parser without keycp, let's patch: add fields. */

/* Actually, let's just re-decode the UTF-8 key back to code points for output.
   That's simpler than reworking the parser. UTF-8 decoding is straightforward. */

static uint32_t *utf8_to_cp(const char *s, size_t len, size_t *out_n) {
    uint32_t *arr = malloc((len + 1) * sizeof(uint32_t));
    if (!arr) { fprintf(stderr, "oom\n"); exit(1); }
    size_t n = 0, i = 0;
    while (i < len) {
        unsigned char c = (unsigned char)s[i];
        uint32_t cp; int extra;
        if (c < 0x80) { cp = c; extra = 0; i++; }
        else if ((c & 0xE0) == 0xC0) { cp = c & 0x1F; extra = 1; i++; }
        else if ((c & 0xF0) == 0xE0) { cp = c & 0x0F; extra = 2; i++; }
        else if ((c & 0xF8) == 0xF0) { cp = c & 0x07; extra = 3; i++; }
        else { free(arr); *out_n = 0; return NULL; }
        for (int k = 0; k < extra; k++) {
            if (i >= len) { free(arr); *out_n = 0; return NULL; }
            unsigned char cc = (unsigned char)s[i++];
            cp = (cp << 6) | (cc & 0x3F);
        }
        arr[n++] = cp;
    }
    *out_n = n;
    return arr;
}

/* Now rewrite output_value properly */
static void output_value2(Buf *b, JVal *v, int level) {
    switch (v->type) {
    case J_NULL: buf_puts(b, "null"); break;
    case J_BOOL: buf_puts(b, v->bval ? "true" : "false"); break;
    case J_NUM: buf_putn(b, v->numtext, v->numlen); break;
    case J_STR: output_string(b, v->str, v->strlen_); break;
    case J_ARR:
        if (v->nitems == 0) { buf_puts(b, "[]"); break; }
        buf_puts(b, "[\n");
        for (size_t i = 0; i < v->nitems; i++) {
            output_indent(b, level + 1);
            output_value2(b, v->items[i], level + 1);
            if (i + 1 < v->nitems) buf_putc(b, ',');
            buf_putc(b, '\n');
        }
        output_indent(b, level);
        buf_putc(b, ']');
        break;
    case J_OBJ:
        if (v->nmembers == 0) { buf_puts(b, "{}"); break; }
        qsort(v->members, v->nmembers, sizeof(JMember), cmp_members);
        buf_puts(b, "{\n");
        for (size_t i = 0; i < v->nmembers; i++) {
            output_indent(b, level + 1);
            size_t kn;
            uint32_t *kcp = utf8_to_cp(v->members[i].key, v->members[i].keylen, &kn);
            if (kcp) {
                output_string(b, kcp, kn);
                free(kcp);
            } else {
                /* fallback: shouldn't happen */
                buf_putc(b, '"');
                buf_putn(b, v->members[i].key, v->members[i].keylen);
                buf_putc(b, '"');
            }
            buf_puts(b, ": ");
            output_value2(b, v->members[i].val, level + 1);
            if (i + 1 < v->nmembers) buf_putc(b, ',');
            buf_putc(b, '\n');
        }
        output_indent(b, level);
        buf_putc(b, '}');
        break;
    default: break;
    }
}

int main(void) {
    /* Read all stdin */
    size_t cap = 65536, len = 0;
    char *data = malloc(cap);
    if (!data) { fprintf(stderr, "oom\n"); return 0; }
    while (1) {
        if (len == cap) {
            cap *= 2;
            data = realloc(data, cap);
            if (!data) { fprintf(stderr, "oom\n"); return 0; }
        }
        size_t r = fread(data + len, 1, cap - len, stdin);
        len += r;
        if (r == 0) break;
    }
    Parser p = { data, len, 0 };
    skip_ws(&p);
    if (p.pos >= p.len) {
        printf("ERR\n");
        free(data);
        return 0;
    }
    JVal *v = NULL;
    if (parse_value(&p, &v) != 0) {
        printf("ERR\n");
        free(data);
        return 0;
    }
    skip_ws(&p);
    if (p.pos != p.len) {
        printf("ERR\n");
        jfree(v);
        free(data);
        return 0;
    }
    Buf out; buf_init(&out);
    output_value2(&out, v, 0);
    buf_putc(&out, '\n');
    fwrite(out.data, 1, out.len, stdout);
    buf_free(&out);
    jfree(v);
    free(data);
    return 0;
}
