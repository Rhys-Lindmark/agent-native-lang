#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <math.h>

typedef struct {
    char *str;
    int major, minor, patch;
    char *prerelease;
    char *build;
    size_t orig_idx;
} Version;

static int is_valid_identifier(const char *s, size_t len) {
    if (len == 0) return 0;
    int has_digit = 0;
    for (size_t i = 0; i < len; i++) {
        char c = s[i];
        if (!isalnum((unsigned char)c) && c != '-') return 0;
        if (isdigit((unsigned char)c)) has_digit = 1;
    }
    if (has_digit) {
        if (s[0] == '0' && len > 1) return 0;
    }
    return 1;
}

static int parse_version(const char *line, size_t len, Version *out, size_t idx) {
    memset(out, 0, sizeof(*out));
    out->str = (char*)line;
    out->orig_idx = idx;

    const char *p = line;
    const char *end = line + len;

    // Parse MAJOR
    const char *dot = memchr(p, '.', end - p);
    if (!dot) return 0;
    size_t major_len = dot - p;
    if (major_len == 0) return 0;
    if (p[0] == '0' && major_len > 1) return 0;
    for (size_t i = 0; i < major_len; i++) {
        if (!isdigit((unsigned char)p[i])) return 0;
    }
    out->major = atoi(p);
    p = dot + 1;

    // Parse MINOR
    dot = memchr(p, '.', end - p);
    if (!dot) return 0;
    size_t minor_len = dot - p;
    if (minor_len == 0) return 0;
    if (p[0] == '0' && minor_len > 1) return 0;
    for (size_t i = 0; i < minor_len; i++) {
        if (!isdigit((unsigned char)p[i])) return 0;
    }
    out->minor = atoi(p);
    p = dot + 1;

    // Parse PATCH
    const char *plus = memchr(p, '+', end - p);
    const char *hyphen = memchr(p, '-', end - p);
    const char *patch_end = hyphen ? hyphen : (plus ? plus : end);

    size_t patch_len = patch_end - p;
    if (patch_len == 0) return 0;
    if (p[0] == '0' && patch_len > 1) return 0;
    for (size_t i = 0; i < patch_len; i++) {
        if (!isdigit((unsigned char)p[i])) return 0;
    }
    out->patch = atoi(p);
    p = patch_end;

    // Parse PRERELEASE
    if (p < end && *p == '-') {
        p++;
        const char *next_dot = memchr(p, '.', end - p);
        const char *prerelease_end = next_dot ? next_dot : (plus ? plus : end);
        size_t prerelease_len = prerelease_end - p;
        if (prerelease_len == 0) return 0;

        // Validate each identifier
        size_t start = 0;
        for (size_t i = 0; i <= prerelease_len; i++) {
            if (i == prerelease_len || p[i] == '.') {
                if (!is_valid_identifier(p + start, i - start)) return 0;
                start = i + 1;
            }
        }
        out->prerelease = (char*)(p - 1);
    }

    // Parse BUILD
    if (p < end && *p == '+') {
        p++;
        size_t build_len = end - p;
        if (build_len == 0) return 0;

        // Validate each identifier
        size_t start = 0;
        int valid = 1;
        for (size_t i = 0; i <= build_len; i++) {
            if (i == build_len || p[i] == '.') {
                if (!is_valid_identifier(p + start, i - start)) {
                    valid = 0;
                    break;
                }
                start = i + 1;
            }
        }
        if (!valid) return 0;
        out->build = (char*)(p - 1);
    }

    // Ensure no extra characters
    if (p != end) return 0;

    return 1;
}

static int cmp_identifiers(const char *a, size_t a_len, const char *b, size_t b_len) {
    int a_is_num = 1, b_is_num = 1;
    for (size_t i = 0; i < a_len; i++) {
        if (!isdigit((unsigned char)a[i])) { a_is_num = 0; break; }
    }
    for (size_t i = 0; i < b_len; i++) {
        if (!isdigit((unsigned char)b[i])) { b_is_num = 0; break; }
    }

    if (a_is_num && b_is_num) {
        // Numeric comparison
        while (a_len > 0 && a[0] == '0') { a++; a_len--; }
        while (b_len > 0 && b[0] == '0') { b++; b_len--; }
        if (a_len != b_len) return a_len < b_len ? -1 : 1;
        return strncmp(a, b, a_len);
    } else if (a_is_num) {
        return -1;
    } else if (b_is_num) {
        return 1;
    } else {
        size_t len = a_len < b_len ? a_len : b_len;
        int cmp = strncmp(a, b, len);
        if (cmp != 0) return cmp;
        if (a_len != b_len) return a_len < b_len ? -1 : 1;
        return 0;
    }
}

static int compare_versions(const void *a, const void *b) {
    const Version *va = (const Version*)a;
    const Version *vb = (const Version*)b;

    if (va->major != vb->major) return va->major < vb->major ? -1 : 1;
    if (va->minor != vb->minor) return va->minor < vb->minor ? -1 : 1;
    if (va->patch != vb->patch) return va->patch < vb->patch ? -1 : 1;

    // Both have prerelease or both don't
    if ((va->prerelease == NULL) != (vb->prerelease == NULL)) {
        return va->prerelease != NULL ? -1 : 1;
    }

    if (va->prerelease && vb->prerelease) {
        const char *pa = va->prerelease + 1;
        const char *pb = vb->prerelease + 1;
        size_t pa_len = strlen(pa);
        size_t pb_len = strlen(pb);

        while (1) {
            const char *dot_a = memchr(pa, '.', pa_len);
            const char *dot_b = memchr(pb, '.', pb_len);
            size_t a_id_len = dot_a ? (size_t)(dot_a - pa) : pa_len;
            size_t b_id_len = dot_b ? (size_t)(dot_b - pb) : pb_len;

            int cmp = cmp_identifiers(pa, a_id_len, pb, b_id_len);
            if (cmp != 0) return cmp;

            if (!dot_a && !dot_b) break;
            if (!dot_a) return -1;
            if (!dot_b) return 1;

            pa = dot_a + 1;
            pb = dot_b + 1;
            pa_len -= a_id_len + 1;
            pb_len -= b_id_len + 1;
        }
    }

    // Equal, preserve input order
    return va->orig_idx < vb->orig_idx ? -1 : 1;
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;
    Version *versions = NULL;
    size_t version_cap = 0;
    size_t version_count = 0;
    size_t invalid_count = 0;

    size_t line_num = 0;
    while ((len = getline(&line, &cap, stdin)) != -1) {
        line_num++;

        // Trim newline
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }

        // Skip empty lines
        if (len == 0) continue;

        // Resize versions array if needed
        if (version_count >= version_cap) {
            size_t new_cap = version_cap ? version_cap * 2 : 8;
            Version *new_versions = realloc(versions, new_cap * sizeof(Version));
            if (!new_versions) {
                free(versions);
                free(line);
                return 1;
            }
            versions = new_versions;
            version_cap = new_cap;
        }

        Version *v = &versions[version_count];
        if (parse_version(line, len, v, version_count)) {
            version_count++;
        } else {
            invalid_count++;
        }
    }

    free(line);

    // Stable sort by precedence
    qsort(versions, version_count, sizeof(Version), compare_versions);

    for (size_t i = 0; i < version_count; i++) {
        puts(versions[i].str);
    }

    printf("invalid %zu\n", invalid_count);

    free(versions);
    return 0;
}
