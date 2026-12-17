#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *line;
    size_t len;
    int valid;
    // parsed
    char *major, *minor, *patch; // pointers into line, null-terminated copies? We'll store offsets
    size_t major_len, minor_len, patch_len;
    int has_pre;
    char *pre; // pointer to prerelease start in line
    size_t pre_len;
    int order; // input order
} Version;

static int is_digit(char c) { return c >= '0' && c <= '9'; }
static int is_ident_char(char c) {
    return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-';
}

// parse numeric part: no leading zero unless exactly "0", at least one digit, up to 30 digits
// returns length if valid, 0 if invalid
static size_t parse_num(const char *s, size_t maxlen) {
    size_t i = 0;
    if (i >= maxlen) return 0;
    if (!is_digit(s[i])) return 0;
    if (s[i] == '0') {
        // must be single '0'
        return 1;
    }
    while (i < maxlen && is_digit(s[i])) i++;
    if (i > 30) return 0;
    return i;
}

// parse identifiers separated by '.', each non-empty run of ident chars
// numeric-only identifiers must not have leading zero unless "0"
// returns total length if valid, 0 if invalid
static size_t parse_identifiers(const char *s, size_t maxlen) {
    size_t i = 0;
    if (maxlen == 0) return 0;
    while (1) {
        size_t start = i;
        while (i < maxlen && is_ident_char(s[i])) i++;
        if (i == start) return 0; // empty identifier
        size_t idlen = i - start;
        // check if numeric-only
        int all_digits = 1;
        for (size_t k = start; k < i; k++) {
            if (!is_digit(s[k])) { all_digits = 0; break; }
        }
        if (all_digits) {
            if (idlen > 1 && s[start] == '0') return 0;
        }
        if (i == maxlen) break;
        if (s[i] != '.') return 0;
        i++;
        if (i == maxlen) return 0; // trailing dot
    }
    return maxlen;
}

static int parse_version(Version *v) {
    const char *s = v->line;
    size_t n = v->len;
    size_t i = 0;
    // major
    size_t ml = parse_num(s + i, n - i);
    if (ml == 0) return 0;
    v->major = v->line + i;
    v->major_len = ml;
    i += ml;
    if (i >= n || s[i] != '.') return 0;
    i++;
    // minor
    size_t mil = parse_num(s + i, n - i);
    if (mil == 0) return 0;
    v->minor = v->line + i;
    v->minor_len = mil;
    i += mil;
    if (i >= n || s[i] != '.') return 0;
    i++;
    // patch
    size_t pl = parse_num(s + i, n - i);
    if (pl == 0) return 0;
    v->patch = v->line + i;
    v->patch_len = pl;
    i += pl;
    v->has_pre = 0;
    v->pre = NULL;
    v->pre_len = 0;
    if (i < n && s[i] == '-') {
        i++;
        size_t rest = n - i;
        // prerelease goes until '+' or end
        size_t j = i;
        while (j < n && s[j] != '+') j++;
        size_t prelen = j - i;
        if (prelen == 0) return 0;
        if (parse_identifiers(s + i, prelen) == 0) return 0;
        v->has_pre = 1;
        v->pre = v->line + i;
        v->pre_len = prelen;
        i = j;
    }
    if (i < n && s[i] == '+') {
        i++;
        size_t rest = n - i;
        if (rest == 0) return 0;
        if (parse_identifiers(s + i, rest) == 0) return 0;
        i = n;
    }
    if (i != n) return 0;
    return 1;
}

// compare numeric strings without leading zeros (guaranteed valid)
static int cmp_num(const char *a, size_t alen, const char *b, size_t blen) {
    if (alen != blen) return alen < blen ? -1 : 1;
    int c = memcmp(a, b, alen);
    if (c < 0) return -1;
    if (c > 0) return 1;
    return 0;
}

// compare prerelease identifiers
static int cmp_pre(const char *a, size_t alen, const char *b, size_t blen) {
    size_t ia = 0, ib = 0;
    while (ia < alen && ib < blen) {
        // get identifier a
        size_t sa = ia;
        while (ia < alen && a[ia] != '.') ia++;
        size_t la = ia - sa;
        size_t sb = ib;
        while (ib < blen && b[ib] != '.') ib++;
        size_t lb = ib - sb;
        const char *pa = a + sa, *pb = b + sb;
        int da = 1, db = 1;
        for (size_t k = 0; k < la; k++) if (!is_digit(pa[k])) { da = 0; break; }
        for (size_t k = 0; k < lb; k++) if (!is_digit(pb[k])) { db = 0; break; }
        if (da && db) {
            int c = cmp_num(pa, la, pb, lb);
            if (c != 0) return c;
        } else if (da && !db) {
            return -1;
        } else if (!da && db) {
            return 1;
        } else {
            size_t minl = la < lb ? la : lb;
            int c = memcmp(pa, pb, minl);
            if (c < 0) return -1;
            if (c > 0) return 1;
            if (la != lb) return la < lb ? -1 : 1;
        }
        if (ia < alen) ia++; // skip '.'
        if (ib < blen) ib++;
    }
    if (ia < alen) return 1; // a has more identifiers
    if (ib < blen) return -1;
    return 0;
}

static int cmp_version(const Version *a, const Version *b) {
    int c = cmp_num(a->major, a->major_len, b->major, b->major_len);
    if (c) return c;
    c = cmp_num(a->minor, a->minor_len, b->minor, b->minor_len);
    if (c) return c;
    c = cmp_num(a->patch, a->patch_len, b->patch, b->patch_len);
    if (c) return c;
    if (a->has_pre && !b->has_pre) return -1;
    if (!a->has_pre && b->has_pre) return 1;
    if (!a->has_pre && !b->has_pre) return 0;
    return cmp_pre(a->pre, a->pre_len, b->pre, b->pre_len);
}

static int cmp_qsort(const void *pa, const void *pb) {
    const Version *a = (const Version *)pa;
    const Version *b = (const Version *)pb;
    int c = cmp_version(a, b);
    if (c) return c;
    if (a->order < b->order) return -1;
    if (a->order > b->order) return 1;
    return 0;
}

int main(void) {
    size_t cap = 16, cnt = 0;
    Version *arr = malloc(cap * sizeof(Version));
    if (!arr) { printf("ERR\n"); return 0; }
    char *line = NULL;
    size_t linecap = 0;
    ssize_t len;
    int order = 0;
    while ((len = getline(&line, &linecap, stdin)) != -1) {
        // strip newline
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        if (len == 0) continue; // skip empty lines
        if (cnt == cap) {
            cap *= 2;
            Version *na = realloc(arr, cap * sizeof(Version));
            if (!na) { printf("ERR\n"); free(arr); free(line); return 0; }
            arr = na;
        }
        Version *v = &arr[cnt];
        v->line = malloc(len + 1);
        if (!v->line) { printf("ERR\n"); free(arr); free(line); return 0; }
        memcpy(v->line, line, len + 1);
        v->len = len;
        v->order = order++;
        v->valid = parse_version(v);
        cnt++;
    }
    free(line);
    // separate valid and invalid counts
    size_t valid_cnt = 0;
    for (size_t i = 0; i < cnt; i++) if (arr[i].valid) valid_cnt++;
    size_t invalid_cnt = cnt - valid_cnt;
    // sort only valid ones: create array of pointers or compact
    Version *valid = malloc((valid_cnt ? valid_cnt : 1) * sizeof(Version));
    if (!valid) { printf("ERR\n"); for (size_t i=0;i<cnt;i++) free(arr[i].line); free(arr); return 0; }
    size_t vi = 0;
    for (size_t i = 0; i < cnt; i++) {
        if (arr[i].valid) valid[vi++] = arr[i];
    }
    qsort(valid, valid_cnt, sizeof(Version), cmp_qsort);
    for (size_t i = 0; i < valid_cnt; i++) {
        fputs(valid[i].line, stdout);
        fputc('\n', stdout);
    }
    printf("invalid %zu\n", invalid_cnt);
    for (size_t i = 0; i < cnt; i++) free(arr[i].line);
    free(arr);
    free(valid);
    return 0;
}
