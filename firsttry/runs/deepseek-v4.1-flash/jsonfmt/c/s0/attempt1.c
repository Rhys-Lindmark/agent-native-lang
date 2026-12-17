#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>

typedef enum {
    J_NULL, J_TRUE, J_FALSE, J_NUMBER, J_STRING, J_ARRAY, J_OBJECT
} JType;

typedef struct JValue JValue;

typedef struct {
    char *key;      /* decoded UTF-8 key */
    uint16_t *key16; /* UTF-16 code units for sorting */
    size_t key16len;
    JValue *val;
} JMember;

struct JValue {
    JType type;
    char *numtext;   /* for numbers: raw text */
    uint16_t *str16; /* for strings: decoded UTF-16 code units */
    size_t str16len;
    JValue **items;  /* array items */
    size_t nitems;
    JMember *members; /* object members */
    size_t nmembers;
};

typedef struct {
    const unsigned char *p;
    const unsigned char *end;
    int ok;
} Parser;

static void free_value(JValue *v);

static void free_value(JValue *v) {
    if (!v) return;
    free(v->numtext);
    free(v->str16);
    if (v->items) {
        for (size_t i = 0; i < v->nitems; i++) free_value(v->items[i]);
        free(v->items);
    }
    if (v->members) {
        for (size_t i = 0; i < v->nmembers; i++) {
            free(v->members[i].key);
            free(v->members[i].key16);
            free_value(v->members[i].val);
        }
        free(v->members);
    }
    free(v);
}

static void skip_ws(Parser *p) {
    while (p->p < p->end) {
        unsigned char c = *p->p;
        if (c == ' ' || c == '\t' || c == '\r' || c == '\n') p->p++;
        else break;
    }
}

static JValue *parse_value(Parser *p);

static int hexval(unsigned char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int parse_hex4(Parser *p, uint32_t *out) {
    if (p->end - p->p < 4) return 0;
    uint32_t v = 0;
    for (int i = 0; i < 4; i++) {
        int h = hexval(p->p[i]);
        if (h < 0) return 0;
        v = (v << 4) | (uint32_t)h;
    }
    p->p += 4;
    *out = v;
    return 1;
}

/* encode UTF-16 array to UTF-8 bytes (handling unpaired surrogates as replacement? 
   We need to keep them for output as \uXXXX. So we store UTF-16 and re-encode later.
   For sorting keys, we use UTF-16 code units directly. */

static int parse_string_raw(Parser *p, uint16_t **out16, size_t *outlen) {
    /* expects p->p at opening quote */
    if (p->p >= p->end || *p->p != '"') return 0;
    p->p++;
    size_t cap = 16, len = 0;
    uint16_t *buf = malloc(cap * sizeof(uint16_t));
    if (!buf) return 0;
    while (1) {
        if (p->p >= p->end) { free(buf); return 0; }
        unsigned char c = *p->p;
        if (c == '"') { p->p++; break; }
        if (c == '\\') {
            p->p++;
            if (p->p >= p->end) { free(buf); return 0; }
            unsigned char e = *p->p++;
            if (e == '"') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x22; }
            else if (e == '\\') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x5C; }
            else if (e == '/') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x2F; }
            else if (e == 'b') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x08; }
            else if (e == 'f') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x0C; }
            else if (e == 'n') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x0A; }
            else if (e == 'r') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x0D; }
            else if (e == 't') { if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);} buf[len++]=0x09; }
            else if (e == 'u') {
                uint32_t u;
                if (!parse_hex4(p, &u)) { free(buf); return 0; }
                if (u >= 0xD800 && u <= 0xDBFF) {
                    /* try to read low surrogate */
                    if (p->end - p->p >= 6 && p->p[0]=='\\' && p->p[1]=='u') {
                        const unsigned char *save = p->p;
                        p->p += 2;
                        uint32_t lo;
                        if (parse_hex4(p, &lo) && lo >= 0xDC00 && lo <= 0xDFFF) {
                            uint32_t cp = 0x10000 + ((u - 0xD800) << 10) + (lo - 0xDC00);
                            /* encode cp to surrogate pair in UTF-16 */
                            if (len+2>cap){cap*=2;buf=realloc(buf,cap*2);}
                            buf[len++] = (uint16_t)u;
                            buf[len++] = (uint16_t)lo;
                            (void)cp;
                            continue;
                        } else {
                            p->p = save;
                        }
                    }
                    /* unpaired high surrogate: keep as-is */
                    if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);}
                    buf[len++] = (uint16_t)u;
                } else if (u >= 0xDC00 && u <= 0xDFFF) {
                    /* unpaired low surrogate: keep as-is */
                    if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);}
                    buf[len++] = (uint16_t)u;
                } else {
                    if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);}
                    buf[len++] = (uint16_t)u;
                }
            } else {
                free(buf); return 0;
            }
        } else if (c < 0x20) {
            free(buf); return 0;
        } else if (c < 0x80) {
            if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);}
            buf[len++] = c;
            p->p++;
        } else {
            /* UTF-8 multi-byte */
            int n;
            uint32_t cp;
            if ((c & 0xE0) == 0xC0) { n = 2; cp = c & 0x1F; }
            else if ((c & 0xF0) == 0xE0) { n = 3; cp = c & 0x0F; }
            else if ((c & 0xF8) == 0xF0) { n = 4; cp = c & 0x07; }
            else { free(buf); return 0; }
            if (p->end - p->p < n) { free(buf); return 0; }
            for (int i = 1; i < n; i++) {
                unsigned char cc = p->p[i];
                if ((cc & 0xC0) != 0x80) { free(buf); return 0; }
                cp = (cp << 6) | (cc & 0x3F);
            }
            /* validate */
            if (n == 2 && cp < 0x80) { free(buf); return 0; }
            if (n == 3 && cp < 0x800) { free(buf); return 0; }
            if (n == 4 && cp < 0x10000) { free(buf); return 0; }
            if (cp > 0x10FFFF) { free(buf); return 0; }
            if (cp >= 0xD800 && cp <= 0xDFFF) { free(buf); return 0; }
            p->p += n;
            if (cp <= 0xFFFF) {
                if (len+1>cap){cap*=2;buf=realloc(buf,cap*2);}
                buf[len++] = (uint16_t)cp;
            } else {
                uint32_t v = cp - 0x10000;
                uint16_t hi = 0xD800 + (v >> 10);
                uint16_t lo = 0xDC00 + (v & 0x3FF);
                if (len+2>cap){cap*=2;buf=realloc(buf,cap*2);}
                buf[len++] = hi;
                buf[len++] = lo;
            }
        }
    }
    *out16 = buf;
    *outlen = len;
    return 1;
}

static int parse_number(Parser *p, char **out) {
    const unsigned char *start = p->p;
    if (p->p < p->end && *p->p == '-') p->p++;
    if (p->p >= p->end) return 0;
    if (*p->p == '0') {
        p->p++;
    } else if (*p->p >= '1' && *p->p <= '9') {
        p->p++;
        while (p->p < p->end && *p->p >= '0' && *p->p <= '9') p->p++;
    } else {
        return 0;
    }
    if (p->p < p->end && *p->p == '.') {
        p->p++;
        if (p->p >= p->end || !(*p->p >= '0' && *p->p <= '9')) return 0;
        while (p->p < p->end && *p->p >= '0' && *p->p <= '9') p->p++;
    }
    if (p->p < p->end && (*p->p == 'e' || *p->p == 'E')) {
        p->p++;
        if (p->p < p->end && (*p->p == '+' || *p->p == '-')) p->p++;
        if (p->p >= p->end || !(*p->p >= '0' && *p->p <= '9')) return 0;
        while (p->p < p->end && *p->p >= '0' && *p->p <= '9') p->p++;
    }
    size_t n = p->p - start;
    char *s = malloc(n + 1);
    if (!s) return 0;
    memcpy(s, start, n);
    s[n] = 0;
    *out = s;
    return 1;
}

static JValue *new_value(JType t) {
    JValue *v = calloc(1, sizeof(JValue));
    if (v) v->type = t;
    return v;
}

static int parse_literal(Parser *p, const char *lit) {
    size_t n = strlen(lit);
    if ((size_t)(p->end - p->p) < n) return 0;
    if (memcmp(p->p, lit, n) != 0) return 0;
    p->p += n;
    return 1;
}

static int cmp_member(const void *a, const void *b) {
    const JMember *ma = a, *mb = b;
    size_t n = ma->key16len < mb->key16len ? ma->key16len : mb->key16len;
    for (size_t i = 0; i < n; i++) {
        if (ma->key16[i] < mb->key16[i]) return -1;
        if (ma->key16[i] > mb->key16[i]) return 1;
    }
    if (ma->key16len < mb->key16len) return -1;
    if (ma->key16len > mb->key16len) return 1;
    return 0;
}

static JValue *parse_object(Parser *p) {
    p->p++; /* { */
    JValue *v = new_value(J_OBJECT);
    if (!v) return NULL;
    size_t cap = 0;
    skip_ws(p);
    if (p->p < p->end && *p->p == '}') {
        p->p++;
        return v;
    }
    while (1) {
        skip_ws(p);
        uint16_t *key16;
        size_t key16len;
        if (!parse_string_raw(p, &key16, &key16len)) {
            free_value(v); return NULL;
        }
        /* convert key16 to UTF-8 string for storage */
        size_t u8cap = key16len * 3 + 1;
        char *key = malloc(u8cap);
        if (!key) { free(key16); free_value(v); return NULL; }
        size_t u8len = 0;
        for (size_t i = 0; i < key16len; i++) {
            uint16_t u = key16[i];
            if (u < 0x80) key[u8len++] = (char)u;
            else if (u < 0x800) {
                key[u8len++] = (char)(0xC0 | (u >> 6));
                key[u8len++] = (char)(0x80 | (u & 0x3F));
            } else {
                key[u8len++] = (char)(0xE0 | (u >> 12));
                key[u8len++] = (char)(0x80 | ((u >> 6) & 0x3F));
                key[u8len++] = (char)(0x80 | (u & 0x3F));
            }
        }
        key[u8len] = 0;
        skip_ws(p);
        if (p->p >= p->end || *p->p != ':') {
            free(key); free(key16); free_value(v); return NULL;
        }
        p->p++;
        JValue *val = parse_value(p);
        if (!val) {
            free(key); free(key16); free_value(v); return NULL;
        }
        if (v->nmembers == cap) {
            cap = cap ? cap * 2 : 4;
            JMember *nm = realloc(v->members, cap * sizeof(JMember));
            if (!nm) { free(key); free(key16); free_value(val); free_value(v); return NULL; }
            v->members = nm;
        }
        v->members[v->nmembers].key = key;
        v->members[v->nmembers].key16 = key16;
        v->members[v->nmembers].key16len = key16len;
        v->members[v->nmembers].val = val;
        v->nmembers++;
        skip_ws(p);
        if (p->p >= p->end) { free_value(v); return NULL; }
        if (*p->p == ',') { p->p++; continue; }
        if (*p->p == '}') { p->p++; break; }
        free_value(v); return NULL;
    }
    /* deduplicate: last wins */
    if (v->nmembers > 1) {
        /* sort stable by key; since qsort not stable, we need to handle duplicates
           by scanning. Simpler: for each pair, if equal, keep later. */
        /* Use a simple O(n^2) dedup since objects are small typically, but could be large.
           Better: sort with index tie-breaker to keep order, then dedup keeping last. */
        /* We'll do: create array of indices, sort by (key, index) so last is later,
           then for each group keep last. */
        typedef struct { JMember *m; size_t idx; } IdxM;
        IdxM *arr = malloc(v->nmembers * sizeof(IdxM));
        if (!arr) { free_value(v); return NULL; }
        for (size_t i = 0; i < v->nmembers; i++) { arr[i].m = &v->members[i]; arr[i].idx = i; }
        /* sort by key then idx */
        int cmp2(const void *a, const void *b) {
            const IdxM *x = a, *y = b;
            size_t n = x->m->key16len < y->m->key16len ? x->m->key16len : y->m->key16len;
            for (size_t i = 0; i < n; i++) {
                if (x->m->key16[i] < y->m->key16[i]) return -1;
                if (x->m->key16[i] > y->m->key16[i]) return 1;
            }
            if (x->m->key16len < y->m->key16len) return -1;
            if (x->m->key16len > y->m->key16len) return 1;
            if (x->idx < y->idx) return -1;
            if (x->idx > y->idx) return 1;
            return 0;
        }
        qsort(arr, v->nmembers, sizeof(IdxM), cmp2);
        /* now dedup: keep last of each group */
        size_t out = 0;
        size_t i = 0;
        while (i < v->nmembers) {
            size_t j = i + 1;
            while (j < v->nmembers) {
                /* compare key of arr[i] and arr[j] */
                JMember *a = arr[i].m, *b = arr[j].m;
                size_t n = a->key16len < b->key16len ? a->key16len : b->key16len;
                int eq = 1;
                for (size_t k = 0; k < n; k++) if (a->key16[k] != b->key16[k]) { eq = 0; break; }
                if (eq && a->key16len != b->key16len) eq = 0;
                if (!eq) break;
                j++;
            }
            /* keep arr[j-1] (last) */
            JMember *keep = arr[j-1].m;
            /* free others in group */
            for (size_t k = i; k < j-1; k++) {
                free(arr[k].m->key);
                free(arr[k].m->key16);
                free_value(arr[k].m->val);
            }
            v->members[out++] = *keep;
            i = j;
        }
        v->nmembers = out;
        free(arr);
    }
    /* sort members by key */
    qsort(v->members, v->nmembers, sizeof(JMember), cmp_member);
    return v;
}

static JValue *parse_array(Parser *p) {
    p->p++; /* [ */
    JValue *v = new_value(J_ARRAY);
    if (!v) return NULL;
    size_t cap = 0;
    skip_ws(p);
    if (p->p < p->end && *p->p == ']') {
        p->p++;
        return v;
    }
    while (1) {
        skip_ws(p);
        JValue *item = parse_value(p);
        if (!item) { free_value(v); return NULL; }
        if (v->nitems == cap) {
            cap = cap ? cap * 2 : 4;
            JValue **ni = realloc(v->items, cap * sizeof(JValue*));
            if (!ni) { free_value(item); free_value(v); return NULL; }
            v->items = ni;
        }
        v->items[v->nitems++] = item;
        skip_ws(p);
        if (p->p >= p->end) { free_value(v); return NULL; }
        if (*p->p == ',') { p->p++; continue; }
        if (*p->p == ']') { p->p++; break; }
        free_value(v); return NULL;
    }
    return v;
}

static JValue *parse_value(Parser *p) {
    skip_ws(p);
    if (p->p >= p->end) return NULL;
    unsigned char c = *p->p;
    if (c == '{') return parse_object(p);
    if (c == '[') return parse_array(p);
    if (c == '"') {
        JValue *v = new_value(J_STRING);
        if (!v) return NULL;
        if (!parse_string_raw(p, &v->str16, &v->str16len)) { free_value(v); return NULL; }
        return v;
    }
    if (c == 't') {
        if (!parse_literal(p, "true")) return NULL;
        return new_value(J_TRUE);
    }
    if (c == 'f') {
        if (!parse_literal(p, "false")) return NULL;
        return new_value(J_FALSE);
    }
    if (c == 'n') {
        if (!parse_literal(p, "null")) return NULL;
        return new_value(J_NULL);
    }
    if (c == '-' || (c >= '0' && c <= '9')) {
        JValue *v = new_value(J_NUMBER);
        if (!v) return NULL;
        if (!parse_number(p, &v->numtext)) { free_value(v); return NULL; }
        return v;
    }
    return NULL;
}

static void print_indent(int level) {
    for (int i = 0; i < level * 2; i++) putchar(' ');
}

static void print_string(const uint16_t *s, size_t len) {
    putchar('"');
    for (size_t i = 0; i < len; i++) {
        uint16_t u = s[i];
        if (u == '"') fputs("\\\"", stdout);
        else if (u == '\\') fputs("\\\\", stdout);
        else if (u == '\n') fputs("\\n", stdout);
        else if (u == '\t') fputs("\\t", stdout);
        else if (u == '\r') fputs("\\r", stdout);
        else if (u < 0x20) printf("\\u%04x", u);
        else if (u >= 0xD800 && u <= 0xDBFF) {
            /* check for low surrogate */
            if (i + 1 < len && s[i+1] >= 0xDC00 && s[i+1] <= 0xDFFF) {
                uint32_t cp = 0x10000 + ((u - 0xD800) << 10) + (s[i+1] - 0xDC00);
                /* encode UTF-8 */
                if (cp < 0x800) {
                    putchar(0xC0 | (cp >> 6));
                    putchar(0x80 | (cp & 0x3F));
                } else if (cp < 0x10000) {
                    putchar(0xE0 | (cp >> 12));
                    putchar(0x80 | ((cp >> 6) & 0x3F));
                    putchar(0x80 | (cp & 0x3F));
                } else {
                    putchar(0xF0 | (cp >> 18));
                    putchar(0x80 | ((cp >> 12) & 0x3F));
                    putchar(0x80 | ((cp >> 6) & 0x3F));
                    putchar(0x80 | (cp & 0x3F));
                }
                i++;
            } else {
                printf("\\u%04x", u);
            }
        } else if (u >= 0xDC00 && u <= 0xDFFF) {
            printf("\\u%04x", u);
        } else if (u < 0x80) {
            putchar((char)u);
        } else if (u < 0x800) {
            putchar(0xC0 | (u >> 6));
            putchar(0x80 | (u & 0x3F));
        } else {
            putchar(0xE0 | (u >> 12));
            putchar(0x80 | ((u >> 6) & 0x3F));
            putchar(0x80 | (u & 0x3F));
        }
    }
    putchar('"');
}

static void print_value(JValue *v, int level) {
    switch (v->type) {
        case J_NULL: fputs("null", stdout); break;
        case J_TRUE: fputs("true", stdout); break;
        case J_FALSE: fputs("false", stdout); break;
        case J_NUMBER: fputs(v->numtext, stdout); break;
        case J_STRING: print_string(v->str16, v->str16len); break;
        case J_ARRAY:
            if (v->nitems == 0) { fputs("[]", stdout); break; }
            fputs("[\n", stdout);
            for (size_t i = 0; i < v->nitems; i++) {
                print_indent(level + 1);
                print_value(v->items[i], level + 1);
                if (i + 1 < v->nitems) putchar(',');
                putchar('\n');
            }
            print_indent(level);
            putchar(']');
            break;
        case J_OBJECT:
            if (v->nmembers == 0) { fputs("{}", stdout); break; }
            fputs("{\n", stdout);
            for (size_t i = 0; i < v->nmembers; i++) {
                print_indent(level + 1);
                /* print key as string from UTF-8? We have key16 */
                print_string(v->members[i].key16, v->members[i].key16len);
                fputs(": ", stdout);
                print_value(v->members[i].val, level + 1);
                if (i + 1 < v->nmembers) putchar(',');
                putchar('\n');
            }
            print_indent(level);
            putchar('}');
            break;
    }
}

int main(void) {
    /* read all stdin */
    size_t cap = 4096, len = 0;
    unsigned char *buf = malloc(cap);
    if (!buf) { printf("ERR\n"); return 0; }
    while (1) {
        if (len == cap) {
            cap *= 2;
            unsigned char *nb = realloc(buf, cap);
            if (!nb) { free(buf); printf("ERR\n"); return 0; }
            buf = nb;
        }
        size_t n = fread(buf + len, 1, cap - len, stdin);
        len += n;
        if (n == 0) break;
    }
    Parser p;
    p.p = buf;
    p.end = buf + len;
    p.ok = 1;
    skip_ws(&p);
    JValue *v = parse_value(&p);
    if (!v) { free(buf); printf("ERR\n"); return 0; }
    skip_ws(&p);
    if (p.p != p.end) { free_value(v); free(buf); printf("ERR\n"); return 0; }
    print_value(v, 0);
    putchar('\n');
    free_value(v);
    free(buf);
    return 0;
}
