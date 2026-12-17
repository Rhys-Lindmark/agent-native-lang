#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    char *line;
    int major;
    int minor;
    int patch;
    char *prerelease;
    char *build;
    size_t original_index;
} Version;

static bool is_digit_str(const char *s) {
    if (!s || !*s) return false;
    for (size_t i = 0; s[i]; ++i) {
        if (!isdigit((unsigned char)s[i])) return false;
    }
    return true;
}

static bool is_valid_identifier(const char *id) {
    if (!id || !*id) return false;
    for (size_t i = 0; id[i]; ++i) {
        unsigned char c = id[i];
        if (!(isalnum(c) || c == '-')) return false;
    }
    if (is_digit_str(id)) {
        if (id[0] == '0' && strlen(id) > 1) return false;
    }
    return true;
}

static int compare_identifiers(const char *a, const char *b) {
    bool a_num = is_digit_str(a);
    bool b_num = is_digit_str(b);

    if (a_num && b_num) {
        long long na = atoll(a);
        long long nb = atoll(b);
        if (na < nb) return -1;
        if (na > nb) return 1;
        return 0;
    }
    if (a_num) return -1;
    if (b_num) return 1;
    return strcmp(a, b);
}

static int compare_versions(const void *a, const void *b) {
    const Version *va = (const Version *)a;
    const Version *vb = (const Version *)b;

    if (va->major != vb->major) return va->major - vb->major;
    if (va->minor != vb->minor) return va->minor - vb->minor;
    if (va->patch != vb->patch) return va->patch - vb->patch;

    bool va_has_pr = va->prerelease != NULL;
    bool vb_has_pr = vb->prerelease != NULL;

    if (va_has_pr && !vb_has_pr) return -1;
    if (!va_has_pr && vb_has_pr) return 1;
    if (!va_has_pr && !vb_has_pr) return 0;

    const char *pa = va->prerelease;
    const char *pb = vb->prerelease;

    while (*pa || *pb) {
        const char *a_next = strchr(pa, '.');
        const char *b_next = strchr(pb, '.');

        size_t a_len = a_next ? (size_t)(a_next - pa) : strlen(pa);
        size_t b_len = b_next ? (size_t)(b_next - pb) : strlen(pb);

        char a_buf[256], b_buf[256];
        if (a_len >= sizeof(a_buf) || b_len >= sizeof(b_buf)) {
            return memcmp(pa, pb, (a_len < b_len) ? a_len : b_len);
        }
        memcpy(a_buf, pa, a_len);
        a_buf[a_len] = '\0';
        memcpy(b_buf, pb, b_len);
        b_buf[b_len] = '\0';

        int cmp = compare_identifiers(a_buf, b_buf);
        if (cmp != 0) return cmp;

        pa += a_len;
        pb += b_len;
        if (*pa == '.') pa++;
        if (*pb == '.') pb++;
    }

    return 0;
}

int main(void) {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;
    Version *versions = NULL;
    size_t count = 0;
    size_t capacity = 0;
    size_t invalid_count = 0;

    while ((read = getline(&line, &len, stdin)) != -1) {
        if (read == 0 || (read == 1 && line[0] == '\n')) continue;

        if (line[read - 1] == '\n') line[read - 1] = '\0';
        if (line[read - 2] == '\r') line[read - 2] = '\0';

        if (strlen(line) == 0) continue;

        char *s = line;
        char *major_str = s;
        char *minor_str = NULL;
        char *patch_str = NULL;
        char *prerelease = NULL;
        char *build = NULL;

        minor_str = strchr(major_str, '.');
        if (!minor_str) { invalid_count++; continue; }
        *minor_str++ = '\0';
        patch_str = strchr(minor_str, '.');
        if (!patch_str) { invalid_count++; continue; }
        *patch_str++ = '\0';

        if (!is_digit_str(major_str) || !is_digit_str(minor_str) || !is_digit_str(patch_str)) {
            invalid_count++;
            continue;
        }

        int major = atoi(major_str);
        int minor = atoi(minor_str);
        int patch = atoi(patch_str);

        char *rest = strchr(patch_str, '-');
        if (rest) {
            *rest++ = '\0';
            prerelease = rest;
            build = strchr(rest, '+');
            if (build) {
                *build++ = '\0';
            }
        } else {
            rest = strchr(patch_str, '+');
            if (rest) {
                *rest++ = '\0';
                build = rest;
            }
        }

        if (prerelease) {
            size_t pre_len = strlen(prerelease);
            if (pre_len == 0) { invalid_count++; continue; }
            for (size_t i = 0; i < pre_len; ) {
                size_t j = i;
                while (j < pre_len && prerelease[j] != '.') j++;
                char id[256];
                size_t id_len = j - i;
                if (id_len >= sizeof(id)) { invalid_count++; goto next; }
                memcpy(id, prerelease + i, id_len);
                id[id_len] = '\0';
                if (!is_valid_identifier(id)) { invalid_count++; goto next; }
                i = j;
                if (i < pre_len && prerelease[i] == '.') i++;
            }
        }

        if (build) {
            size_t build_len = strlen(build);
            if (build_len == 0) { invalid_count++; continue; }
            for (size_t i = 0; i < build_len; ) {
                size_t j = i;
                while (j < build_len && build[j] != '.') j++;
                char id[256];
                size_t id_len = j - i;
                if (id_len >= sizeof(id)) { invalid_count++; goto next; }
                memcpy(id, build + i, id_len);
                id[id_len] = '\0';
                if (!is_valid_identifier(id)) { invalid_count++; goto next; }
                i = j;
                if (i < build_len && build[i] == '.') i++;
            }
        }

        if (major_str[0] == '0' && strlen(major_str) > 1) { invalid_count++; goto next; }
        if (minor_str[0] == '0' && strlen(minor_str) > 1) { invalid_count++; goto next; }
        if (patch_str[0] == '0' && strlen(patch_str) > 1) { invalid_count++; goto next; }

        if (count >= capacity) {
            capacity = capacity ? capacity * 2 : 16;
            Version *new_versions = realloc(versions, capacity * sizeof(Version));
            if (!new_versions) { fprintf(stderr, "ERR\n"); return 1; }
            versions = new_versions;
        }

        versions[count].line = strdup(line);
        versions[count].major = major;
        versions[count].minor = minor;
        versions[count].patch = patch;
        versions[count].prerelease = prerelease ? strdup(prerelease) : NULL;
        versions[count].build = build ? strdup(build) : NULL;
        versions[count].original_index = count;
        count++;

next:
        continue;
    }

    qsort(versions, count, sizeof(Version), compare_versions);

    for (size_t i = 0; i < count; ++i) {
        puts(versions[i].line);
    }

    printf("invalid %zu\n", invalid_count);

    for (size_t i = 0; i < count; ++i) {
        free(versions[i].line);
        free(versions[i].prerelease);
        free(versions[i].build);
    }
    free(versions);
    free(line);

    return 0;
}
