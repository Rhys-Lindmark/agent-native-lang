#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Maximum line length we support */
#define MAX_LINE 1024

/* Structure to hold a parsed version for sorting */
typedef struct {
    char *original;       /* The original string as read from input */
    int major[3];         /* MAJOR, MINOR, PATCH stored as strings (we'll compare numerically) */
    char *major_str;      /* Actually store as strings and compare numerically */
    char *minor_str;
    char *patch_str;
    char *prerelease;     /* NULL if no prerelease */
    char *build;          /* NULL if no build */
    int index;            /* Original order index for stable sort */
} Version;

/* Helper: check if a string is a valid numeric identifier with no leading zeros (except "0") */
static int is_valid_numeric_no_leading_zero(const char *s, int len) {
    if (len == 0) return 0;
    /* All characters must be digits */
    for (int i = 0; i < len; i++) {
        if (!isdigit((unsigned char)s[i])) return 0;
    }
    /* No leading zero unless it's exactly "0" */
    if (len > 1 && s[0] == '0') return 0;
    return 1;
}

/* Helper: check if a string consists only of alphanumeric and hyphen characters */
static int is_valid_identifier_chars(const char *s, int len) {
    if (len == 0) return 0;
    for (int i = 0; i < len; i++) {
        char c = s[i];
        if (!(isalnum((unsigned char)c) || c == '-')) return 0;
    }
    return 1;
}

/* Parse and validate a version string. Returns 1 if valid, 0 if invalid. */
static int parse_version(const char *line, Version *v) {
    v->original = strdup(line);
    v->prerelease = NULL;
    v->build = NULL;
    v->major_str = NULL;
    v->minor_str = NULL;
    v->patch_str = NULL;

    const char *p = line;
    
    /* Check for empty or whitespace-only lines - but we skip empty lines before calling this */
    /* Validate the whole string has no spaces/tabs etc. */
    for (const char *q = p; *q; q++) {
        if (*q == ' ' || *q == '\t' || *q == '\r' || *q == '\n') {
            return 0;
        }
    }

    /* Parse MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD] */
    
    /* Find the start of prerelease/build part */
    const char *dash_pos = strchr(p, '-');
    const char *plus_pos = strchr(p, '+');
    
    /* Determine where the core version ends */
    const char *core_end = NULL;
    const char *pre_start = NULL;
    const char *build_start = NULL;
    
    if (dash_pos && plus_pos) {
        if (dash_pos < plus_pos) {
            /* Format: X.Y.Z-pre+build */
            core_end = dash_pos;
            pre_start = dash_pos + 1;
            build_start = plus_pos + 1;
            /* Ensure no '-' after '+' */
            if (strchr(build_start, '-')) return 0;
            /* Ensure no '+' in prerelease */
            if (strchr(pre_start, '+')) return 0;
        } else {
            /* '+' comes before '-', which is invalid format */
            return 0;
        }
    } else if (dash_pos) {
        /* Format: X.Y.Z-pre */
        core_end = dash_pos;
        pre_start = dash_pos + 1;
        build_start = NULL;
    } else if (plus_pos) {
        /* Format: X.Y.Z+build */
        core_end = plus_pos;
        pre_start = NULL;
        build_start = plus_pos + 1;
    } else {
        /* Format: X.Y.Z */
        core_end = p + strlen(p);
        pre_start = NULL;
        build_start = NULL;
    }
    
    /* Parse core version: MAJOR.MINOR.PATCH */
    const char *dot1 = memchr(p, '.', core_end - p);
    if (!dot1) return 0;
    const char *rest_after_dot1 = dot1 + 1;
    const char *dot2 = memchr(rest_after_dot1, '.', core_end - rest_after_dot1);
    if (!dot2) return 0;
    const char *rest_after_dot2 = dot2 + 1;
    
    /* MAJOR */
    int major_len = dot1 - p;
    if (major_len == 0 || major_len > 30) return 0;
    if (!is_valid_numeric_no_leading_zero(p, major_len)) return 0;
    v->major_str = strndup(p, major_len);
    
    /* MINOR */
    int minor_len = dot2 - rest_after_dot1;
    if (minor_len == 0 || minor_len > 30) return 0;
    if (!is_valid_numeric_no_leading_zero(rest_after_dot1, minor_len)) return 0;
    v->minor_str = strndup(rest_after_dot1, minor_len);
    
    /* PATCH */
    int patch_len = core_end - rest_after_dot2;
    if (patch_len == 0 || patch_len > 30) return 0;
    if (!is_valid_numeric_no_leading_zero(rest_after_dot2, patch_len)) return 0;
    v->patch_str = strndup(rest_after_dot2, patch_len);
    
    /* PRERELEASE */
    if (pre_start) {
        int pre_len;
        if (build_start) {
            /* prerelease ends at the '+' sign */
            pre_len = (build_start - 1) - pre_start;
        } else {
            pre_len = strlen(pre_start);
        }
        if (pre_len == 0) return 0;
        
        /* Validate prerelease identifiers */
        const char *pp = pre_start;
        while (pp < pre_start + pre_len) {
            const char *next_dot = memchr(pp, '.', (pre_start + pre_len) - pp);
            int id_len;
            if (next_dot) {
                id_len = next_dot - pp;
            } else {
                id_len = (pre_start + pre_len) - pp;
            }
            if (id_len == 0) return 0;
            if (!is_valid_identifier_chars(pp, id_len)) return 0;
            /* If all digits, no leading zero */
            int all_digits = 1;
            for (int i = 0; i < id_len; i++) {
                if (!isdigit((unsigned char)pp[i])) {
                    all_digits = 0;
                    break;
                }
            }
            if (all_digits) {
                if (!is_valid_numeric_no_leading_zero(pp, id_len)) return 0;
            }
            pp += id_len;
            if (next_dot) pp++; /* skip dot */
        }
        v->prerelease = strndup(pre_start, pre_len);
    }
    
    /* BUILD */
    if (build_start) {
        int build_len = strlen(build_start);
        if (build_len == 0) return 0;
        
        const char *bp = build_start;
        while (bp < build_start + build_len) {
            const char *next_dot = memchr(bp, '.', (build_start + build_len) - bp);
            int id_len;
            if (next_dot) {
                id_len = next_dot - bp;
            } else {
                id_len = (build_start + build_len) - bp;
            }
            if (id_len == 0) return 0;
            if (!is_valid_identifier_chars(bp, id_len)) return 0;
            bp += id_len;
            if (next_dot) bp++;
        }
        v->build = strndup(build_start, build_len);
    }
    
    return 1;
}

/* Compare two numeric strings (as decimal integers, up to 30 digits). 
   Returns negative if a < b, positive if a > b, 0 if equal. */
static int compare_numeric_strings(const char *a, const char *b) {
    int la = strlen(a);
    int lb = strlen(b);
    if (la != lb) return la - lb;
    return strcmp(a, b);
}

/* Check if a string is purely numeric */
static int is_purely_numeric(const char *s) {
    if (!s || !*s) return 0;
    for (const char *p = s; *p; p++) {
        if (!isdigit((unsigned char)*p)) return 0;
    }
    return 1;
}

/* Compare two prerelease identifier strings */
static int compare_prerelease_ids(const char *a, const char *b) {
    int a_num = is_purely_numeric(a);
    int b_num = is_purely_numeric(b);
    
    if (a_num && b_num) {
        return compare_numeric_strings(a, b);
    } else if (a_num) {
        /* Numeric identifiers have lower precedence than non-numeric */
        return -1;
    } else if (b_num) {
        return 1;
    } else {
        /* Both are alphanumeric, compare by ASCII */
        return strcmp(a, b);
    }
}

/* Compare two prerelease strings */
static int compare_prereleases(const char *a, const char *b) {
    /* NULL means no prerelease, which has higher precedence */
    if (!a && !b) return 0;
    if (!a) return 1;  /* no prerelease > has prerelease */
    if (!b) return -1; /* has prerelease < no prerelease */
    
    /* Split into identifiers and compare one by one */
    const char *pa = a;
    const char *pb = b;
    
    while (*pa && *pb) {
        /* Extract identifier from a */
        const char *end_a = pa;
        while (*end_a && *end_a != '.') end_a++;
        int len_a = end_a - pa;
        char *id_a = strndup(pa, len_a);
        
        /* Extract identifier from b */
        const char *end_b = pb;
        while (*end_b && *end_b != '.') end_b++;
        int len_b = end_b - pb;
        char *id_b = strndup(pb, len_b);
        
        int cmp = compare_prerelease_ids(id_a, id_b);
        free(id_a);
        free(id_b);
        
        if (cmp != 0) return cmp;
        
        pa = end_a;
        pb = end_b;
        if (*pa == '.') pa++;
        if (*pb == '.') pb++;
    }
    
    /* One ran out of identifiers */
    if (*pa && !*pb) return 1;  /* a has more identifiers, so a > b */
    if (!*pa && *pb) return -1; /* b has more identifiers, so a < b */
    return 0;
}

/* Comparison function for qsort */
static int version_cmp(const void *va, const void *vb) {
    const Version *a = (const Version *)va;
    const Version *b = (const Version *)vb;
    
    /* Compare MAJOR */
    int cmp = compare_numeric_strings(a->major_str, b->major_str);
    if (cmp != 0) return cmp;
    
    /* Compare MINOR */
    cmp = compare_numeric_strings(a->minor_str, b->minor_str);
    if (cmp != 0) return cmp;
    
    /* Compare PATCH */
    cmp = compare_numeric_strings(a->patch_str, b->patch_str);
    if (cmp != 0) return cmp;
    
    /* Compare PRERELEASE */
    cmp = compare_prereleases(a->prerelease, b->prerelease);
    if (cmp != 0) return cmp;
    
    /* Equal precedence: maintain original order (stable sort simulation via index) */
    return a->index - b->index;
}

int main(void) {
    Version *versions = NULL;
    int nversions = 0;
    int cap = 0;
    int invalid_count = 0;
    int index = 0;
    
    char line[MAX_LINE];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline */
        size_t len = strlen(line);
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        if (len > 0 && line[len-1] == '\r') {
            line[len-1] = '\0';
            len--;
        }
        
        /* Skip empty lines */
        if (len == 0) continue;
        
        Version v;
        memset(&v, 0, sizeof(v));
        v.index = index++;
        
        if (parse_version(line, &v)) {
            /* Add to array */
            if (nversions >= cap) {
                cap = cap ? cap * 2 : 64;
                versions = realloc(versions, cap * sizeof(Version));
            }
            versions[nversions++] = v;
        } else {
            invalid_count++;
            /* Free any allocated strings in v if parse partially succeeded */
            free(v.original);
            free(v.major_str);
            free(v.minor_str);
            free(v.patch_str);
            free(v.prerelease);
            free(v.build);
        }
    }
    
    /* Sort */
    if (nversions > 1) {
        qsort(versions, nversions, sizeof(Version), version_cmp);
    }
    
    /* Output */
    for (int i = 0; i < nversions; i++) {
        printf("%s\n", versions[i].original);
    }
    
    printf("invalid %d\n", invalid_count);
    
    /* Cleanup */
    for (int i = 0; i < nversions; i++) {
        free(versions[i].original);
        free(versions[i].major_str);
        free(versions[i].minor_str);
        free(versions[i].patch_str);
        free(versions[i].prerelease);
        free(versions[i].build);
    }
    free(versions);
    
    return 0;
}
