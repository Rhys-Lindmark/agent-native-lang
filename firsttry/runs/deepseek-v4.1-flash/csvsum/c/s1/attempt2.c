#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <limits.h>
#include <errno.h>

typedef struct {
    char *data;
    size_t len;
    size_t cap;
} Buf;

static void buf_init(Buf *b) {
    b->data = NULL;
    b->len = 0;
    b->cap = 0;
}

static void buf_free(Buf *b) {
    free(b->data);
    b->data = NULL;
    b->len = 0;
    b->cap = 0;
}

static int buf_reserve(Buf *b, size_t need) {
    if (need <= b->cap) return 0;
    size_t ncap = b->cap ? b->cap : 64;
    while (ncap < need) {
        if (ncap > SIZE_MAX / 2) { ncap = need; break; }
        ncap *= 2;
    }
    char *nd = realloc(b->data, ncap);
    if (!nd) return -1;
    b->data = nd;
    b->cap = ncap;
    return 0;
}

static int buf_push(Buf *b, char c) {
    if (b->len + 1 > b->cap) {
        if (buf_reserve(b, b->len + 1) < 0) return -1;
    }
    b->data[b->len++] = c;
    return 0;
}

static int buf_push_str(Buf *b, const char *s, size_t n) {
    if (b->len + n > b->cap) {
        if (buf_reserve(b, b->len + n) < 0) return -1;
    }
    memcpy(b->data + b->len, s, n);
    b->len += n;
    return 0;
}

static int read_all(FILE *f, Buf *out) {
    char tmp[65536];
    size_t n;
    while ((n = fread(tmp, 1, sizeof tmp, f)) > 0) {
        if (buf_push_str(out, tmp, n) < 0) return -1;
    }
    if (ferror(f)) return -1;
    return 0;
}

typedef struct {
    const char *s;
    size_t len;
    size_t pos;
} Parser;

typedef struct {
    char **fields;
    size_t *lens;
    size_t count;
    size_t cap;
} Fields;

static void fields_init(Fields *f) {
    f->fields = NULL;
    f->lens = NULL;
    f->count = 0;
    f->cap = 0;
}

static void fields_free(Fields *f) {
    for (size_t i = 0; i < f->count; i++) free(f->fields[i]);
    free(f->fields);
    free(f->lens);
    f->fields = NULL;
    f->lens = NULL;
    f->count = 0;
    f->cap = 0;
}

static int fields_add(Fields *f, char *data, size_t len) {
    if (f->count == f->cap) {
        size_t ncap = f->cap ? f->cap * 2 : 8;
        char **nf = realloc(f->fields, ncap * sizeof(char *));
        if (!nf) return -1;
        f->fields = nf;
        size_t *nl = realloc(f->lens, ncap * sizeof(size_t));
        if (!nl) return -1;
        f->lens = nl;
        f->cap = ncap;
    }
    f->fields[f->count] = data;
    f->lens[f->count] = len;
    f->count++;
    return 0;
}

static int parse_record(Parser *p, Fields *out) {
    out->count = 0;
    if (p->pos >= p->len) return 1;

    for (;;) {
        Buf field;
        buf_init(&field);
        int quoted = 0;

        if (p->pos < p->len && p->s[p->pos] == '"') {
            quoted = 1;
            p->pos++;
            int closed = 0;
            while (p->pos < p->len) {
                char c = p->s[p->pos];
                if (c == '"') {
                    if (p->pos + 1 < p->len && p->s[p->pos + 1] == '"') {
                        if (buf_push(&field, '"') < 0) { buf_free(&field); return -1; }
                        p->pos += 2;
                    } else {
                        p->pos++;
                        closed = 1;
                        break;
                    }
                } else {
                    if (buf_push(&field, c) < 0) { buf_free(&field); return -1; }
                    p->pos++;
                }
            }
            if (!closed) { buf_free(&field); return -1; }
            if (p->pos < p->len) {
                char c = p->s[p->pos];
                if (c != ',' && c != '\n') { buf_free(&field); return -1; }
            }
        } else {
            while (p->pos < p->len) {
                char c = p->s[p->pos];
                if (c == ',') break;
                if (c == '\n') break;
                if (c == '"') { buf_free(&field); return -1; }
                if (buf_push(&field, c) < 0) { buf_free(&field); return -1; }
                p->pos++;
            }
        }

        if (buf_push(&field, '\0') < 0) { buf_free(&field); return -1; }
        char *data = field.data;
        size_t len = field.len - 1;
        if (fields_add(out, data, len) < 0) { buf_free(&field); return -1; }

        if (p->pos >= p->len) {
            return 0;
        }
        char c = p->s[p->pos];
        if (c == ',') {
            p->pos++;
            continue;
        } else if (c == '\n') {
            p->pos++;
            return 0;
        } else {
            return -1;
        }
    }
}

static int cmp_group(const void *a, const void *b) {
    const Group *ga = a;
    const Group *gb = b;
    return strcmp(ga->key, gb->key);
}

typedef struct {
    char *key;
    long long sum;
} Group;

static int parse_int(const char *s, size_t len, long long *out) {
    if (len == 0) return -1;
    size_t i = 0;
    int neg = 0;
    if (s[0] == '-') {
        neg = 1;
        i = 1;
        if (len == 1) return -1;
    }
    long long val = 0;
    for (; i < len; i++) {
        char c = s[i];
        if (c < '0' || c > '9') return -1;
        int d = c - '0';
        if (val > (LLONG_MAX - d) / 10) return -1;
        val = val * 10 + d;
    }
    *out = neg ? -val : val;
    return 0;
}

int main(void) {
    Buf input;
    buf_init(&input);
    if (read_all(stdin, &input) < 0) {
        printf("ERR\n");
        buf_free(&input);
        return 0;
    }

    /* Find first newline separating "G V" line from CSV data */
    size_t nl = 0;
    while (nl < input.len && input.data[nl] != '\n') nl++;

    /* Parse first line "G V" (present whether or not there is a newline) */
    {
        const char *line = input.data;
        size_t llen = nl;
        size_t sp = (size_t)-1;
        for (size_t i = 0; i < llen; i++) {
            if (line[i] == ' ') {
                if (sp != (size_t)-1) { printf("ERR\n"); buf_free(&input); return 0; }
                sp = i;
            }
        }
        if (sp == (size_t)-1 || sp == 0 || sp == llen - 1) {
            printf("ERR\n");
            buf_free(&input);
            return 0;
        }

        char *gname = malloc(sp + 1);
        char *vname = malloc(llen - sp);
        if (!gname || !vname) { free(gname); free(vname); printf("ERR\n"); buf_free(&input); return 0; }
        memcpy(gname, line, sp);
        gname[sp] = '\0';
        memcpy(vname, line + sp + 1, llen - sp - 1);
        vname[llen - sp - 1] = '\0';

        if (nl >= input.len) {
            /* No CSV data */
            free(gname); free(vname);
            buf_free(&input);
            return 0;
        }

        Parser p;
        p.s = input.data;
        p.len = input.len;
        p.pos = nl + 1;

        Fields hdr;
        fields_init(&hdr);
        int r = parse_record(&p, &hdr);
        if (r != 0) {
            printf("ERR\n");
            free(gname); free(vname);
            fields_free(&hdr);
            buf_free(&input);
            return 0;
        }

        if (hdr.count == 1 && hdr.lens[0] == 0) {
            printf("ERR\n");
            free(gname); free(vname);
            fields_free(&hdr);
            buf_free(&input);
            return 0;
        }

        long gidx = -1, vidx = -1;
        for (size_t i = 0; i < hdr.count; i++) {
            for (size_t j = 0; j < i; j++) {
                if (hdr.lens[i] == hdr.lens[j] &&
                    memcmp(hdr.fields[i], hdr.fields[j], hdr.lens[i]) == 0) {
                    printf("ERR\n");
                    free(gname); free(vname);
                    fields_free(&hdr);
                    buf_free(&input);
                    return 0;
                }
            }
            if (hdr.lens[i] == strlen(gname) && memcmp(hdr.fields[i], gname, hdr.lens[i]) == 0) {
                gidx = (long)i;
            }
            if (hdr.lens[i] == strlen(vname) && memcmp(hdr.fields[i], vname, hdr.lens[i]) == 0) {
                vidx = (long)i;
            }
        }

        if (gidx < 0 || vidx < 0) {
            printf("ERR\n");
            free(gname); free(vname);
            fields_free(&hdr);
            buf_free(&input);
            return 0;
        }

        Group *groups = NULL;
        size_t ngroups = 0, capgroups = 0;

        for (;;) {
            Fields rec;
            fields_init(&rec);
            r = parse_record(&p, &rec);
            if (r == 1) {
                fields_free(&rec);
                break;
            }
            if (r < 0) {
                printf("ERR\n");
                free(gname); free(vname);
                fields_free(&hdr);
                fields_free(&rec);
                for (size_t i = 0; i < ngroups; i++) free(groups[i].key);
                free(groups);
                buf_free(&input);
                return 0;
            }

            if (rec.count == 1 && rec.lens[0] == 0) {
                fields_free(&rec);
                continue;
            }

            if (rec.count != hdr.count) {
                printf("ERR\n");
                free(gname); free(vname);
                fields_free(&hdr);
                fields_free(&rec);
                for (size_t i = 0; i < ngroups; i++) free(groups[i].key);
                free(groups);
                buf_free(&input);
                return 0;
            }

            long long val;
            if (parse_int(rec.fields[vidx], rec.lens[vidx], &val) < 0) {
                printf("ERR\n");
                free(gname); free(vname);
                fields_free(&hdr);
                fields_free(&rec);
                for (size_t i = 0; i < ngroups; i++) free(groups[i].key);
                free(groups);
                buf_free(&input);
                return 0;
            }

            char *key = rec.fields[gidx];
            size_t keylen = rec.lens[gidx];
            size_t gi = 0;
            int found = 0;
            for (; gi < ngroups; gi++) {
                if (strlen(groups[gi].key) == keylen &&
                    memcmp(groups[gi].key, key, keylen) == 0) {
                    found = 1;
                    break;
                }
            }
            if (!found) {
                if (ngroups == capgroups) {
                    size_t ncap = capgroups ? capgroups * 2 : 8;
                    Group *ng = realloc(groups, ncap * sizeof(Group));
                    if (!ng) {
                        printf("ERR\n");
                        free(gname); free(vname);
                        fields_free(&hdr);
                        fields_free(&rec);
                        for (size_t i = 0; i < ngroups; i++) free(groups[i].key);
                        free(groups);
                        buf_free(&input);
                        return 0;
                    }
                    groups = ng;
                    capgroups = ncap;
                }
                char *k = malloc(keylen + 1);
                if (!k) {
                    printf("ERR\n");
                    free(gname); free(vname);
                    fields_free(&hdr);
                    fields_free(&rec);
                    for (size_t i = 0; i < ngroups; i++) free(groups[i].key);
                    free(groups);
                    buf_free(&input);
                    return 0;
                }
                memcpy(k, key, keylen);
                k[keylen] = '\0';
                groups[ngroups].key = k;
                groups[ngroups].sum = 0;
                gi = ngroups;
                ngroups++;
            }
            long long old = groups[gi].sum;
            if ((val > 0 && old > LLONG_MAX - val) ||
                (val < 0 && old < LLONG_MIN - val)) {
                printf("ERR\n");
                free(gname); free(vname);
                fields_free(&hdr);
                fields_free(&rec);
                for (size_t i = 0; i < ngroups; i++) free(groups[i].key);
                free(groups);
                buf_free(&input);
                return 0;
            }
            groups[gi].sum = old + val;

            fields_free(&rec);
        }

        if (ngroups > 1) {
            qsort(groups, ngroups, sizeof(Group), cmp_group);
        }

        for (size_t i = 0; i < ngroups; i++) {
            printf("%s\t%lld\n", groups[i].key, groups[i].sum);
        }

        for (size_t i = 0; i < ngroups; i++) free(groups[i].key);
        free(groups);
        free(gname);
        free(vname);
        fields_free(&hdr);
        buf_free(&input);
        return 0;
    }
}
