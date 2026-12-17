#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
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

/* Read entire stdin into buffer. Returns 0 on success. */
static int read_all(FILE *f, Buf *out) {
    char tmp[65536];
    size_t n;
    while ((n = fread(tmp, 1, sizeof tmp, f)) > 0) {
        if (buf_push_str(out, tmp, n) < 0) return -1;
    }
    if (ferror(f)) return -1;
    return 0;
}

/* Parser state */
typedef struct {
    const char *s;
    size_t len;
    size_t pos;
} Parser;

/* Parse one record (list of fields). Returns:
   0 = record parsed (fields appended to fields buffer)
   1 = EOF (no record)
   -1 = error
   The record ends after a newline or EOF. Empty line (single empty field) is
   represented as one empty field; caller decides to skip.
*/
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

/* Parse one record. Returns 0 ok, 1 EOF, -1 error. */
static int parse_record(Parser *p, Fields *out) {
    out->count = 0;
    if (p->pos >= p->len) return 1;

    /* Check for empty line: a single empty field record.
       We treat it as one empty field. */
    for (;;) {
        /* Parse one field starting at p->pos */
        Buf field;
        buf_init(&field);
        int quoted = 0;

        if (p->pos < p->len && p->s[p->pos] == '"') {
            quoted = 1;
            p->pos++; /* skip opening quote */
            int closed = 0;
            while (p->pos < p->len) {
                char c = p->s[p->pos];
                if (c == '"') {
                    if (p->pos + 1 < p->len && p->s[p->pos + 1] == '"') {
                        if (buf_push(&field, '"') < 0) { buf_free(&field); return -1; }
                        p->pos += 2;
                    } else {
                        p->pos++; /* skip closing quote */
                        closed = 1;
                        break;
                    }
                } else {
                    if (buf_push(&field, c) < 0) { buf_free(&field); return -1; }
                    p->pos++;
                }
            }
            if (!closed) { buf_free(&field); return -1; }
            /* After closing quote must be comma, newline, or EOF */
            if (p->pos < p->len) {
                char c = p->s[p->pos];
                if (c != ',' && c != '\n') { buf_free(&field); return -1; }
            }
        } else {
            /* Unquoted field */
            while (p->pos < p->len) {
                char c = p->s[p->pos];
                if (c == ',') break;
                if (c == '\n') break;
                if (c == '"') { buf_free(&field); return -1; }
                if (buf_push(&field, c) < 0) { buf_free(&field); return -1; }
                p->pos++;
            }
        }

        /* Ensure NUL termination */
        if (buf_push(&field, '\0') < 0) { buf_free(&field); return -1; }
        char *data = field.data;
        size_t len = field.len - 1;
        if (fields_add(out, data, len) < 0) { buf_free(&field); return -1; }

        if (p->pos >= p->len) {
            /* End of input: record ends */
            return 0;
        }
        char c = p->s[p->pos];
        if (c == ',') {
            p->pos++;
            continue; /* next field */
        } else if (c == '\n') {
            p->pos++;
            return 0;
        } else {
            /* Should not happen given checks above */
            return -1;
        }
    }
}

/* Compare strings byte-wise for qsort */
static int cmp_str(const void *a, const void *b) {
    const char *sa = *(const char * const *)a;
    const char *sb = *(const char * const *)b;
    return strcmp(sa, sb);
}

/* Group entry */
typedef struct {
    char *key;
    long long sum;
} Group;

static int cmp_group(const void *a, const void *b) {
    const Group *ga = a;
    const Group *gb = b;
    return strcmp(ga->key, gb->key);
}

/* Validate integer: optional '-', then digits, no other chars, at least one digit */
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
        /* overflow check */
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

    Parser p;
    p.s = input.data;
    p.len = input.len;
    p.pos = 0;

    Fields header;
    fields_init(&header);

    int r = parse_record(&p, &header);
    if (r != 0) {
        /* No header or error */
        printf("ERR\n");
        fields_free(&header);
        buf_free(&input);
        return 0;
    }

    /* Header must not be empty line (single empty field) */
    if (header.count == 1 && header.lens[0] == 0) {
        printf("ERR\n");
        fields_free(&header);
        buf_free(&input);
        return 0;
    }

    /* Find G and V columns */
    long gidx = -1, vidx = -1;
    for (size_t i = 0; i < header.count; i++) {
        /* Check distinctness: compare with all previous */
        for (size_t j = 0; j < i; j++) {
            if (header.lens[i] == header.lens[j] &&
                memcmp(header.fields[i], header.fields[j], header.lens[i]) == 0) {
                printf("ERR\n");
                fields_free(&header);
                buf_free(&input);
                return 0;
            }
        }
    }

    /* The first line is "G V" — but wait, the task says:
       "Input: the first line is `G V`: the names of the group column and the value
        column, separated by one space. The rest of stdin is CSV text:"
       So the first line is NOT part of the CSV. We need to parse it separately. */

    /* Oops: we misread. Let's redo: the first line is "G V". */
    fields_free(&header);
    buf_free(&input);

    /* Re-read: we need to split input into first line and rest. */
    /* Re-read stdin? We can't. So let's restructure: read all, find first newline. */

    /* Actually we already consumed input. Let's restart logic: */
    /* We'll re-read by resetting. But stdin is consumed. So we need to have
       read it differently. Let's just redo from scratch with correct logic. */

    /* Since we already read everything into `input`, we can work with it. */
    /* Find first newline */
    size_t nl = 0;
    while (nl < input.len && input.data[nl] != '\n') nl++;

    if (nl >= input.len) {
        /* No newline: only first line, no CSV data */
        /* Still need to validate first line format "G V" */
        /* Check: exactly one space, no other spaces? "separated by one space" */
        /* We'll be lenient: must have exactly one space and no other whitespace? */
        /* Let's require: non-empty G, one space, non-empty V, no other spaces. */
        const char *line = input.data;
        size_t llen = input.len;
        /* find space */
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
        /* No data records -> print nothing */
        buf_free(&input);
        return 0;
    }

    /* Parse first line: "G V" */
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
        /* Store G and V names */
        char *gname = malloc(sp + 1);
        char *vname = malloc(llen - sp);
        if (!gname || !vname) { free(gname); free(vname); printf("ERR\n"); buf_free(&input); return 0; }
        memcpy(gname, line, sp);
        gname[sp] = '\0';
        memcpy(vname, line + sp + 1, llen - sp - 1);
        vname[llen - sp - 1] = '\0';

        /* Now parse CSV starting after newline */
        p.s = input.data;
        p.len = input.len;
        p.pos = nl + 1;

        Fields hdr;
        fields_init(&hdr);
        r = parse_record(&p, &hdr);
        if (r != 0) {
            printf("ERR\n");
            free(gname); free(vname);
            fields_free(&hdr);
            buf_free(&input);
            return 0;
        }

        /* Header must not be empty line */
        if (hdr.count == 1 && hdr.lens[0] == 0) {
            printf("ERR\n");
            free(gname); free(vname);
            fields_free(&hdr);
            buf_free(&input);
            return 0;
        }

        /* Check distinctness and find G, V */
        gidx = -1; vidx = -1;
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

        /* Process data records */
        Group *groups = NULL;
        size_t ngroups = 0, capgroups = 0;

        for (;;) {
            Fields rec;
            fields_init(&rec);
            r = parse_record(&p, &rec);
            if (r == 1) {
                fields_free(&rec);
                break; /* EOF */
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

            /* Skip empty line record (single empty field) */
            if (rec.count == 1 && rec.lens[0] == 0) {
                fields_free(&rec);
                continue;
            }

            /* Must have same number of fields as header */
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

            /* Parse V field */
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

            /* Find or add group */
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
            /* Add value, check overflow */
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

        /* Sort groups by key byte order */
        if (ngroups > 1) {
            qsort(groups, ngroups, sizeof(Group), cmp_group);
        }

        /* Output */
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
