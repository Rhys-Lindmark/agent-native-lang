#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    char *raw;
    __int128_t major, minor, patch;
    bool has_pre;
    char **pre_ids;
    int pre_count;
    int original_index;
} Version;

typedef enum { NUM, ALPH } IdType;

typedef struct {
    IdType type;
    __int128_t num;
    char *str;
} Identifier;

bool is_numeric(const char *s) {
    if (!s || *s == '\0') return false;
    while (*s) {
        if (!isdigit(*s)) return false;
        s++;
    }
    return true;
}

bool parse_version(char *line, Version *v) {
    char *p = line;
    char *saveptr;

    // Major
    char *endptr;
    if (*p == '0' && isdigit(p[1])) return false;
    v->major = 0;
    while (*p >= '0' && *p <= '9') {
        v->major = v->major * 10 + (*p - '0');
        p++;
    }
    if (*p != '.') return false;
    p++;

    // Minor
    if (*p == '0' && isdigit(p[1])) return false;
    v->minor = 0;
    while (*p >= '0' && *p <= '9') {
        v->minor = v->minor * 10 + (*p - '0');
        p++;
    }
    if (*p != '.') return false;
    p++;

    // Patch
    if (*p == '0' && isdigit(p[1])) return false;
    v->patch = 0;
    while (*p >= '0' && *p <= '9') {
        v->patch = v->patch * 10 + (*p - '0');
        p++;
    }

    v->has_pre = false;
    if (*p == '-') {
        v->has_pre = true;
        p++;
        char *pre_start = p;
        while (*p && *p != '+') p++;
        int pre_len = p - pre_start;
        char *pre_str = strndup(pre_start, pre_len);
        
        v->pre_ids = NULL;
        v->pre_count = 0;
        char *token = strtok_r(pre_str, ".", &saveptr);
        while (token) {
            if (*token == '\0') return false; // Empty identifier
            if (is_numeric(token)) {
                if (*token == '0' && strlen(token) > 1) {
                    free(pre_str); return false;
                }
            }
            v->pre_ids = realloc(v->pre_ids, sizeof(char*) * (v->pre_count + 1));
            v->pre_ids[v->pre_count++] = strdup(token);
            token = strtok_r(NULL, ".", &saveptr);
        }
        free(pre_str);
    }

    if (*p == '+') {
        p++;
        while (*p) {
            if (!isalnum(*p) && *p != '-' && *p != '.') return false;
            p++;
        }
    } else if (*p != '\0') {
        return false;
    }

    return true;
}

int compare_versions(const void *a, const void *b) {
    const Version *va = (const Version *)a;
    const Version *vb = (const Version *)b;

    if (va->major != vb->major) return (va->major > vb->major) ? 1 : -1;
    if (va->minor != vb->minor) return (va->minor > vb->minor) ? 1 : -1;
    if (va->patch != vb->patch) return (va->patch > vb->patch) ? 1 : -1;

    if (va->has_pre && !vb->has_pre) return -1;
    if (!va->has_pre && vb->has_pre) return 1;
    if (!va->has_pre && !vb->has_pre) return 0;

    int min_count = va->pre_count < vb->pre_count ? va->pre_count : vb->pre_count;
    for (int i = 0; i < min_count; i++) {
        bool a_num = is_numeric(va->pre_ids[i]);
        bool b_num = is_numeric(vb->pre_ids[i]);

        if (a_num && b_num) {
            __int128_t an = 0, bn = 0;
            for (char *p = va->pre_ids[i]; *p; p++) an = an * 10 + (*p - '0');
            for (char *p = vb->pre_ids[i]; *p; p++) bn = bn * 10 + (*p - '0');
            if (an != bn) return (an > bn) ? 1 : -1;
        } else if (!a_num && !b_num) {
            int cmp = strcmp(va->pre_ids[i], vb->pre_ids[i]);
            if (cmp != 0) return cmp;
        } else {
            return a_num ? -1 : 1;
        }
    }
    if (va->pre_count != vb->pre_count) return (va->pre_count > vb->pre_count) ? 1 : -1;
    return 0;
}

int main() {
    char line[1024];
    Version *versions = NULL;
    int count = 0;
    int invalid = 0;

    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        if (line[0] == '\0') continue;

        Version v = {0};
        v.raw = strdup(line);
        v.original_index = count;

        if (parse_version(line, &v)) {
            versions = realloc(versions, sizeof(Version) * (count + 1));
            versions[count++] = v;
        } else {
            free(v.raw);
            invalid++;
        }
    }

    if (count > 0) {
        // Stable sort using a temporary array since qsort isn't stable
        Version *sorted = malloc(sizeof(Version) * count);
        memcpy(sorted, versions, sizeof(Version) * count);
        
        // Custom merge sort or similar for stability, but since we have original_index:
        int cmp_stable(const void *a, const void *b) {
            int res = compare_versions(a, b);
            if (res == 0) return ((Version*)a)->original_index - ((Version*)b)->original_index;
            return res;
        }
        qsort(sorted, count, sizeof(Version), cmp_stable);

        for (int i = 0; i < count; i++) {
            printf("%s\n", sorted[i].raw);
            // Clean up
            for(int j=0; j<sorted[i].pre_count; j++) free(sorted[i].pre_ids[j]);
            free(sorted[i].pre_ids);
            free(sorted[i].raw);
        }
        free(sorted);
    }

    printf("invalid %d\n", invalid);
    return 0;
}
