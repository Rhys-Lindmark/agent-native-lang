#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *line;
    unsigned long major, minor, patch;
    int has_pre;
    /* pre identifiers: array of strings, each is an identifier */
    char **pre_ids;
    int n_pre;
    int input_order;
} Version;

static int is_valid_number(const char *s, size_t len) {
    if (len == 0) return 0;
    for (size_t i = 0; i < len; i++) {
        if (!isdigit((unsigned char)s[i])) return 0;
    }
    /* No leading zero unless it's "0" itself */
    if (len > 1 && s[0] == '0') return 0;
    return 1;
}

/* Parse a version line. Returns 1 if valid, 0 otherwise.
   On success, fills in v fields (allocates memory for pre_ids and their contents).
*/
static int parse_version(const char *line, Version *v) {
    memset(v, 0, sizeof(*v));
    
    const char *p = line;
    size_t len = strlen(line);
    
    /* We need to split into MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD] */
    /* Find the start of build metadata (+) */
    const char *plus_pos = NULL;
    for (size_t i = 0; i < len; i++) {
        if (line[i] == '+') {
            plus_pos = &line[i];
            break;
        }
    }
    
    /* The core part is up to '+' or end */
    const char *core_end = plus_pos ? plus_pos : line + len;
    size_t core_len = core_end - line;
    
    /* Find '-' that starts prerelease within core */
    /* But we must be careful: the first '-' after the three numbers starts prerelease */
    /* Let's find the positions of the two dots separating major.minor.patch */
    
    /* Find first dot */
    const char *dot1 = memchr(line, '.', core_len);
    if (!dot1) return 0;
    
    /* Check major part */
    size_t major_len = dot1 - line;
    if (!is_valid_number(line, major_len)) return 0;
    
    /* Find second dot after dot1 */
    const char *rest2 = dot1 + 1;
    const char *dot2 = memchr(rest2, '.', core_len - (rest2 - line));
    if (!dot2) return 0;
    
    /* Check minor part */
    size_t minor_len = dot2 - rest2;
    if (!is_valid_number(rest2, minor_len)) return 0;
    
    /* Now from dot2+1 to either '-' or core_end is patch */
    const char *patch_start = dot2 + 1;
    size_t remaining_core = core_len - (patch_start - line);
    
    /* Find hyphen for prerelease */
    const char *hyphen_pos = NULL;
    for (size_t i = 0; i < remaining_core; i++) {
        if (patch_start[i] == '-') {
            hyphen_pos = &patch_start[i];
            break;
        }
    }
    
    const char *patch_end = hyphen_pos ? hyphen_pos : core_end;
    size_t patch_len = patch_end - patch_start;
    
    if (!is_valid_number(patch_start, patch_len)) return 0;
    
    /* Parse numbers */
    /* Since they can have up to 30 digits, use strtoul with base 10 */
    /* Actually, 30 decimal digits can exceed unsigned long on some platforms? 
       unsigned long is at least 64 bits which holds up to ~20 digits. 
       So we need arbitrary precision comparison or string-based numeric comparison.
       
       For simplicity in this task, let's compare numerically as strings since no leading zeros.
       If lengths differ, longer number is larger. If same length, lexicographic works for equal-length digit strings.
    */
    
    /* Store as strings for comparison later, but also try to store as big integers via string comparison */
    /* We'll keep the string representations for major, minor, patch */
    
    /* Actually, let me reconsider: we need to compare them numerically. With up to 30 digits, we cannot fit in standard integer types reliably. Let's use string comparison for numeric values where there are no leading zeros. */
    
    /* Copy the original line */
    v->line = strdup(line);
    if (!v->line) return 0;
    
    /* Extract major, minor, patch as substrings for comparison */
    /* We'll store pointers/offsets instead of duplicating everything */
    /* For simplicity, let's just store the whole parsed structure differently */
    
    /* Let me redo: store major, minor, patch as char arrays (null-terminated copies) */
    /* Actually, I'll change the approach: compare by extracting these parts during sort using helper functions */
    
    /* Hmm, this is getting complex. Let me simplify by storing string copies of major, minor, patch and comparing them numerically via helper function. */
    
    /* Free any previous allocations if reusing */
    /* Major */
    char major_str[31], minor_str[31], patch_str[31];
    memcpy(major_str, line, major_len);
    major_str[major_len] = '\0';
    memcpy(minor_str, rest2, minor_len);
    minor_str[minor_len] = '\0';
    memcpy(patch_str, patch_start, patch_len);
    patch_str[patch_len] = '\0';
    
    /* For now, let's assume we can compare these as strings numerically. We need a helper. */
    
    /* Pre-release handling */
    if (hyphen_pos) {
        v->has_pre = 1;
        const char *pre_start = hyphen_pos + 1;
        const char *pre_end = core_end;
        size_t pre_len = pre_end - pre_start;
        
        if (pre_len == 0) {
            /* Empty prerelease after '-' is invalid */
            free(v->line);
            v->line = NULL;
            return 0;
        }
        
        /* Split pre_start..pre_end by '.' */
        /* Count identifiers */
        int count = 1;
        for (size_t i = 0; i < pre_len; i++) {
            if (pre_start[i] == '.') count++;
        }
        
        v->n_pre = count;
        v->pre_ids = calloc(count, sizeof(char*));
        if (!v->pre_ids) {
            free(v->line);
            v->line = NULL;
            return 0;
        }
        
        const char *cur = pre_start;
        const char *end = pre_start + pre_len;
        for (int i = 0; i < count; i++) {
            const char *next_dot = memchr(cur, '.', end - cur);
            const char *ident_end = next_dot ? next_dot : end;
            size_t id_len = ident_end - cur;
            
            if (id_len == 0) {
                /* Empty identifier is invalid */
                for (int j = 0; j < i; j++) free(v->pre_ids[j]);
                free(v->pre_ids);
                free(v->line);
                v->line = NULL;
                return 0;
            }
            
            /* Validate identifier: non-empty run of [0-9A-Za-z-] */
            int all_digits = 1;
            for (size_t k = 0; k < id_len; k++) {
                char c = cur[k];
                if (!(isalnum((unsigned char)c) || c == '-')) {
                    for (int j = 0; j < i; j++) free(v->pre_ids[j]);
                    free(v->pre_ids);
                    free(v->line);
                    v->line = NULL;
                    return 0;
                }
                if (!isdigit((unsigned char)c)) all_digits = 0;
            }
            
            /* If all digits, check no leading zero */
            if (all_digits && id_len > 1 && cur[0] == '0') {
                for (int j = 0; j < i; j++) free(v->pre_ids[j]);
                free(v->pre_ids);
                free(v->line);
                v->line = NULL;
                return 0;
            }
            
            v->pre_ids[i] = strndup(cur, id_len);
            if (!v->pre_ids[i]) {
                for (int j = 0; j < i; j++) free(v->pre_ids[j]);
                free(v->pre_ids);
                free(v->line);
                v->line = NULL;
                return 0;
            }
            
            cur = ident_end + 1;
        }
    } else {
        v->has_pre = 0;
        v->n_pre = 0;
        v->pre_ids = NULL;
    }
    
    /* Build metadata validation */
    if (plus_pos) {
        const char *build_start = plus_pos + 1;
        const char *build_end = line + len;
        size_t build_len = build_end - build_start;
        
        if (build_len == 0) {
            /* Empty build is invalid */
            if (v->pre_ids) {
                for (int i = 0; i < v->n_pre; i++) free(v->pre_ids[i]);
                free(v->pre_ids);
            }
            free(v->line);
            v->line = NULL;
            return 0;
        }
        
        /* Split by '.' and validate each identifier */
        const char *cur = build_start;
        while (cur <= build_end) {
            const char *next_dot = memchr(cur, '.', build_end - cur);
            const char *ident_end = next_dot ? next_dot : build_end;
            size_t id_len = ident_end - cur;
            
            if (id_len == 0) {
                /* Empty identifier */
                if (v->pre_ids) {
                    for (int i = 0; i < v->n_pre; i++) free(v->pre_ids[i]);
                    free(v->pre_ids);
                }
                free(v->line);
                v->line = NULL;
                return 0;
            }
            
            for (size_t k = 0; k < id_len; k++) {
                char c = cur[k];
                if (!(isalnum((unsigned char)c) || c == '-')) {
                    if (v->pre_ids) {
                        for (int i = 0; i < v->n_pre; i++) free(v->pre_ids[i]);
                        free(v->pre_ids);
                    }
                    free(v->line);
                    v->line = NULL;
                    return 0;
                }
            }
            
            cur = ident_end + 1;
        }
    }
    
    /* Store major, minor, patch strings for comparison */
    /* We need to add these to Version struct... let me redefine */
    
    return 1;
}

/* Compare two numeric strings representing non-negative integers without leading zeros */
static int cmp_num_str(const char *a, const char *b) {
    size_t la = strlen(a), lb = strlen(b);
    if (la != lb) return (la < lb) ? -1 : 1;
    return strcmp(a, b);
}

/* Helper to get major/minor/patch strings from a version line */
static void extract_mmp(const char *line, char *major, char *minor, char *patch) {
    const char *dot1 = strchr(line, '.');
    const char *dot2 = dot1 ? strchr(dot1 + 1, '.') : NULL;
    const char *hyphen = dot2 ? strchr(dot2 + 1, '-') : NULL;
    const char *plus = dot2 ? strchr(dot2 + 1, '+') : NULL;
    
    /* Determine patch end */
    const char *patch_end;
    if (hyphen) patch_end = hyphen;
    else if (plus) patch_end = plus;
    else patch_end = line + strlen(line);
    
    size_t ml = dot1 - line;
    size_t mn = dot2 - (dot1 + 1);
    size_t pl = patch_end - (dot2 + 1);
    
    strncpy(major, line, ml);
    major[ml] = '\0';
    strncpy(minor, dot1 + 1, mn);
    minor[mn] = '\0';
    strncpy(patch, dot2 + 1, pl);
    patch[pl] = '\0';
}

static int is_numeric_ident(const char *s) {
    for (const char *p = s; *p; p++) {
        if (!isdigit((unsigned char)*p)) return 0;
    }
    return 1;
}

static int cmp_pre_ident(const char *a, const char *b) {
    int na = is_numeric_ident(a);
    int nb = is_numeric_ident(b);
    
    if (na && nb) {
        return cmp_num_str(a, b);
    }
    if (na && !nb) return -1; /* numeric lower than alpha */
    if (!na && nb) return 1;
    return strcmp(a, b);
}

static int cmp_versions(const Version *a, const Version *b) {
    char amaj[31], amin[31], apat[31];
    char bmaj[31], bmin[31], bpat[31];
    
    extract_mmp(a->line, amaj, amin, apat);
    extract_mmp(b->line, bmaj, bmin, bpat);
    
    int c = cmp_num_str(amaj, bmaj);
    if (c != 0) return c;
    c = cmp_num_str(amin, bmin);
    if (c != 0) return c;
    c = cmp_num_str(apat, bpat);
    if (c != 0) return c;
    
    /* Same major.minor.patch */
    if (a->has_pre && !b->has_pre) return -1;
    if (!a->has_pre && b->has_pre) return 1;
    if (!a->has_pre && !b->has_pre) return 0;
    
    /* Both have prerelease */
    int min_n = a->n_pre < b->n_pre ? a->n_pre : b->n_pre;
    for (int i = 0; i < min_n; i++) {
        c = cmp_pre_ident(a->pre_ids[i], b->pre_ids[i]);
        if (c != 0) return c;
    }
    
    if (a->n_pre < b->n_pre) return -1;
    if (a->n_pre > b->n_pre) return 1;
    
    return 0;
}

static int qsort_cmp(const void *pa, const void *pb) {
    const Version *a = (const Version *)pa;
    const Version *b = (const Version *)pb;
    int c = cmp_versions(a, b);
    if (c != 0) return c;
    /* Stable sort fallback by input order */
    return a->input_order - b->input_order;
}

int main(void) {
    Version *versions = NULL;
    size_t cap = 0, n = 0;
    int invalid_count = 0;
    int order = 0;
    
    char *line_buf = NULL;
    size_t line_cap = 0;
    ssize_t read;
    
    while ((read = getline(&line_buf, &line_cap, stdin)) != -1) {
        /* Remove trailing newline/carriage return */
        if (read > 0 && line_buf[read - 1] == '\n') {
            line_buf[--read] = '\0';
        }
        if (read > 0 && line_buf[read - 1] == '\r') {
            line_buf[--read] = '\0';
        }
        
        /* Skip empty lines */
        if (read == 0) continue;
        
        Version v;
        if (parse_version(line_buf, &v)) {
            if (n >= cap) {
                cap = cap ? cap * 2 : 16;
                versions = realloc(versions, cap * sizeof(Version));
                if (!versions) {
                    fprintf(stderr, "ERR\n");
                    exit(0);
                }
            }
            v.input_order = order++;
            versions[n++] = v;
        } else {
            invalid_count++;
        }
    }
    
    free(line_buf);
    
    /* Sort */
    if (n > 0) {
        qsort(versions, n, sizeof(Version), qsort_cmp);
    }
    
    /* Output */
    for (size_t i = 0; i < n; i++) {
        printf("%s\n", versions[i].line);
    }
    
    printf("invalid %d\n", invalid_count);
    
    /* Cleanup */
    for (size_t i = 0; i < n; i++) {
        free(versions[i].line);
        if (versions[i].pre_ids) {
            for (int j = 0; j < versions[i].n_pre; j++) {
                free(versions[i].pre_ids[j]);
            }
            free(versions[i].pre_ids);
        }
    }
    free(versions);
    
    return 0;
}
