#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *line;
    char *major;
    char *minor;
    char *patch;
    char *prerelease; // NULL if none
    int has_prerelease;
    int orig_index;
} Version;

static int is_digit_char(char c) { return c >= '0' && c <= '9'; }
static int is_ident_char(char c) {
    return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-';
}

// parse a numeric part: digits, no leading zero unless single "0"
// returns pointer after digits, or NULL on error
static char *parse_numeric_part(char *p, char **out_start, size_t *out_len) {
    char *start = p;
    if (!is_digit_char(*p)) return NULL;
    if (*p == '0') {
        p++;
        // next must not be digit
        if (is_digit_char(*p)) return NULL;
    } else {
        while (is_digit_char(*p)) p++;
    }
    *out_start = start;
    *out_len = (size_t)(p - start);
    return p;
}

// parse identifiers separated by '.', each non-empty run of ident chars
// numeric_only flag: if 1, numeric identifiers must not have leading zero
// returns pointer after identifiers or NULL on error
static char *parse_identifiers(char *p, int numeric_only, char **out_start, size_t *out_len) {
    char *start = p;
    for (;;) {
        char *id_start = p;
        while (is_ident_char(*p)) p++;
        if (p == id_start) return NULL; // empty identifier
        // check numeric-only identifier
        int all_digits = 1;
        for (char *q = id_start; q < p; q++) {
            if (!is_digit_char(*q)) { all_digits = 0; break; }
        }
        if (numeric_only && all_digits && (p - id_start) > 1 && id_start[0] == '0') {
            return NULL;
        }
        if (*p == '.') {
            p++;
            continue;
        }
        break;
    }
    *out_start = start;
    *out_len = (size_t)(p - start);
    return p;
}

static int parse_version(const char *line, Version *v) {
    size_t len = strlen(line);
    if (len == 0) return 0;
    char *buf = strdup(line);
    if (!buf) return 0;
    char *p = buf;

    char *maj_s, *min_s, *pat_s;
    size_t maj_l, min_l, pat_l;
    p = parse_numeric_part(p, &maj_s, &maj_l);
    if (!p || *p != '.') { free(buf); return 0; }
    p++;
    p = parse_numeric_part(p, &min_s, &min_l);
    if (!p || *p != '.') { free(buf); return 0; }
    p++;
    p = parse_numeric_part(p, &pat_s, &pat_l);
    if (!p) { free(buf); return 0; }

    char *pre_s = NULL;
    size_t pre_l = 0;
    int has_pre = 0;

    if (*p == '-') {
        p++;
        char *s; size_t l;
        p = parse_identifiers(p, 1, &s, &l);
        if (!p) { free(buf); return 0; }
        pre_s = s; pre_l = l; has_pre = 1;
    }

    if (*p == '+') {
        p++;
        char *s; size_t l;
        p = parse_identifiers(p, 0, &s, &l);
        if (!p) { free(buf); return 0; }
    }

    if (*p != '\0') { free(buf); return 0; }

    // success: copy parts
    v->line = strdup(line);
    if (!v->line) { free(buf); return 0; }
    v->major = strndup(maj_s, maj_l);
    v->minor = strndup(min_s, min_l);
    v->patch = strndup(pat_s, pat_l);
    if (has_pre) {
        v->prerelease = strndup(pre_s, pre_l);
        v->has_prerelease = 1;
    } else {
        v->prerelease = NULL;
        v->has_prerelease = 0;
    }
    free(buf);
    return 1;
}

// compare two numeric strings (no leading zeros, arbitrary length)
static int cmp_numeric(const char *a, const char *b) {
    size_t la = strlen(a), lb = strlen(b);
    if (la != lb) return la < lb ? -1 : 1;
    int c = strcmp(a, b);
    if (c < 0) return -1;
    if (c > 0) return 1;
    return 0;
}

// compare identifiers: return -1,0,1
static int cmp_identifier(const char *a, size_t la, const char *b, size_t lb) {
    int a_num = 1, b_num = 1;
    for (size_t i = 0; i < la; i++) if (!is_digit_char(a[i])) { a_num = 0; break; }
    for (size_t i = 0; i < lb; i++) if (!is_digit_char(b[i])) { b_num = 0; break; }
    if (a_num && b_num) {
        // compare numerically (leading zeros not allowed for prerelease numeric ids)
        if (la != lb) return la < lb ? -1 : 1;
        int c = memcmp(a, b, la);
        if (c < 0) return -1;
        if (c > 0) return 1;
        return 0;
    }
    if (a_num && !b_num) return -1;
    if (!a_num && b_num) return 1;
    // both non-numeric: ASCII order
    size_t m = la < lb ? la : lb;
    int c = memcmp(a, b, m);
    if (c < 0) return -1;
    if (c > 0) return 1;
    if (la < lb) return -1;
    if (la > lb) return 1;
    return 0;
}

// compare prerelease strings identifier by identifier
static int cmp_prerelease(const char *a, const char *b) {
    // both non-NULL
    const char *pa = a, *pb = b;
    for (;;) {
        const char *ea = pa; while (*ea && *ea != '.') ea++;
        const char *eb = pb; while (*eb && *eb != '.') eb++;
        size_t la = (size_t)(ea - pa), lb = (size_t)(eb - pb);
        int c = cmp_identifier(pa, la, pb, lb);
        if (c != 0) return c;
        int enda = (*ea == '\0'), endb = (*eb == '\0');
        if (enda && endb) return 0;
        if (enda) return -1; // a has fewer identifiers
        if (endb) return 1;
        pa = ea + 1;
        pb = eb + 1;
    }
}

static int cmp_version(const Version *a, const Version *b) {
    int c = cmp_numeric(a->major, b->major);
    if (c) return c;
    c = cmp_numeric(a->minor, b->minor);
    if (c) return c;
    c = cmp_numeric(a->patch, b->patch);
    if (c) return c;
    if (a->has_prerelease && !b->has_prerelease) return -1;
    if (!a->has_prerelease && b->has_prerelease) return 1;
    if (!a->has_prerelease && !b->has_prerelease) return 0;
    return cmp_prerelease(a->prerelease, b->prerelease);
}

static int cmp_qsort(const void *pa, const void *pb) {
    const Version *a = *(const Version *const *)pa;
    const Version *b = *(const Version *const *)pb;
    int c = cmp_version(a, b);
    if (c != 0) return c;
    if (a->orig_index < b->orig_index) return -1;
    if (a->orig_index > b->orig_index) return 1;
    return 0;
}

int main(void) {
    size_t cap = 16, n = 0;
    Version *arr = malloc(cap * sizeof(Version));
    if (!arr) { printf("ERR\n"); return 0; }

    char *line = NULL;
    size_t linecap = 0;
    ssize_t len;
    int invalid = 0;
    int idx = 0;

    while ((len = getline(&line, &linecap, stdin)) != -1) {
        // strip trailing newline (and possible \r)
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        if (len == 0) continue; // skip empty lines
        Version v;
        memset(&v, 0, sizeof(v));
        if (parse_version(line, &v)) {
            v.orig_index = idx++;
            if (n == cap) {
                cap *= 2;
                Version *na = realloc(arr, cap * sizeof(Version));
                if (!na) { printf("ERR\n"); free(line); return 0; }
                arr = na;
            }
            arr[n++] = v;
        } else {
            invalid++;
        }
    }
    free(line);

    // sort stable by (version, orig_index)
    Version **ptrs = malloc(n * sizeof(Version *));
    if (!ptrs && n > 0) { printf("ERR\n"); return 0; }
    for (size_t i = 0; i < n; i++) ptrs[i] = &arr[i];
    qsort(ptrs, n, sizeof(Version *), cmp_qsort);

    for (size_t i = 0; i < n; i++) {
        fputs(ptrs[i]->line, stdout);
        fputc('\n', stdout);
    }
    printf("invalid %d\n", invalid);

    free(ptrs);
    for (size_t i = 0; i < n; i++) {
        free(arr[i].line);
        free(arr[i].major);
        free(arr[i].minor);
        free(arr[i].patch);
        free(arr[i].prerelease);
    }
    free(arr);
    return 0;
}
