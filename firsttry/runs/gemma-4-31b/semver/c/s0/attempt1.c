#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *full_text;
    char *major, *minor, *patch;
    int major_len, minor_len, patch_len;
    char *pre_str;
    int pre_count;
    char **pre_ids;
    int *pre_is_num;
    int original_index;
} Version;

int is_num_id(const char *s) {
    if (!s || *s == '\0') return 0;
    while (*s) {
        if (!isdigit((unsigned char)*s)) return 0;
        s++;
    }
    return 1;
}

int compare_big_int(const char *s1, const char *s2) {
    int len1 = strlen(s1);
    int len2 = strlen(s2);
    if (len1 != len2) return len1 - len2;
    return strcmp(s1, s2);
}

int compare_pre_ids(const char *id1, const char *id2, int is_num1, int is_num2) {
    if (is_num1 && is_num2) return compare_big_int(id1, id2);
    if (is_num1) return -1;
    if (is_num2) return 1;
    return strcmp(id1, id2);
}

int compare_versions(const void *a, const void *b) {
    const Version *v1 = (const Version *)a;
    const Version *v2 = (const Version *)b;

    if (compare_big_int(v1->major, v2->major) != 0) return compare_big_int(v1->major, v2->major);
    if (compare_big_int(v1->minor, v2->minor) != 0) return compare_big_int(v1->minor, v2->minor);
    if (compare_big_int(v1->patch, v2->patch) != 0) return compare_big_int(v1->patch, v2->patch);

    if (v1->pre_str && !v2->pre_str) return -1;
    if (!v1->pre_str && v2->pre_str) return 1;
    if (!v1->pre_str && !v2->pre_str) return 0;

    int min_ids = v1->pre_count < v2->pre_count ? v1->pre_count : v2->pre_count;
    for (int i = 0; i < min_ids; i++) {
        int res = compare_pre_ids(v1->pre_ids[i], v2->pre_ids[i], v1->pre_is_num[i], v2->pre_is_num[i]);
        if (res != 0) return res;
    }
    return v1->pre_count - v2->pre_count;
}

int validate_decimal(const char *s) {
    if (!s || *s == '\0') return 0;
    if (*s == '0' && *(s + 1) != '\0') return 0;
    while (*s) {
        if (!isdigit((unsigned char)*s)) return 0;
        s++;
    }
    return 1;
}

int validate_pre_id(const char *s) {
    if (!s || *s == '\0') return 0;
    int all_digits = 1;
    for (int i = 0; s[i]; i++) {
        if (!isalnum((unsigned char)s[i]) && s[i] != '-') return 0;
        if (!isdigit((unsigned char)s[i])) all_digits = 0;
    }
    if (all_digits && s[0] == '0' && s[1] != '\0') return 0;
    return 1;
}

int main() {
    char line[1024];
    Version *versions = NULL;
    int v_count = 0, invalid_count = 0;

    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        if (line[0] == '\0') continue;

        char *work = strdup(line);
        int valid = 1;
        char *major = work, *minor, *patch, *pre = NULL, *build = NULL;

        char *p1 = strchr(major, '.');
        if (!p1) { valid = 0; } else {
            *p1 = 0; minor = p1 + 1;
            char *p2 = strchr(minor, '.');
            if (!p2) { valid = 0; } else {
                *p2 = 0; patch = p2 + 1;
                char *p3 = strpbrk(patch, "-+");
                if (p3) {
                    if (*p3 == '-') {
                        *p3 = 0;
                        pre = p3 + 1;
                        char *p4 = strchr(pre, '+');
                        if (p4) { *p4 = 0; build = p4 + 1; }
                    } else {
                        *p3 = 0;
                        build = p3 + 1;
                    }
                }
            }
        }

        if (valid && validate_decimal(major) && validate_decimal(minor) && validate_decimal(patch)) {
            if (pre) {
                int ids = 0;
                char *tmp = strdup(pre), *tok = strtok(tmp, ".");
                while (tok) { ids++; tok = strtok(NULL, "."); }
                if (ids == 0) valid = 0;
                else {
                    char **ids_list = malloc(ids * sizeof(char *));
                    int *is_num = malloc(ids * sizeof(int));
                    int curr = 0;
                    tok = strtok(tmp, ".");
                    while (tok) {
                        if (!validate_pre_id(tok)) { valid = 0; break; }
                        ids_list[curr] = strdup(tok);
                        is_num[curr] = is_num_id(tok);
                        curr++;
                        tok = strtok(NULL, ".");
                    }
                    if (valid) {
                        Version v = {strdup(line), major, minor, patch, 0, 0, 0, pre, ids, ids_list, is_num, v_count};
                        versions = realloc(versions, (v_count + 1) * sizeof(Version));
                        versions[v_count++] = v;
                    } else {
                        for (int i = 0; i < curr; i++) free(ids_list[i]);
                        free(ids_list); free(is_num);
                    }
                    free(tmp);
                }
            } else {
                Version v = {strdup(line), major, minor, patch, 0, 0, 0, NULL, 0, NULL, NULL, v_count};
                versions = realloc(versions, (v_count + 1) * sizeof(Version));
                versions[v_count++] = v;
            }
        } else {
            valid = 0;
        }

        if (!valid) invalid_count++;
        free(work);
    }

    if (v_count > 0) {
        qsort(versions, v_count, sizeof(Version), compare_versions);
        for (int i = 0; i < v_count; i++) {
            printf("%s\n", versions[i].full_text);
            free(versions[i].full_text);
            if (versions[i].pre_ids) {
                for (int j = 0; j < versions[i].pre_count; j++) free(versions[i].pre_ids[j]);
                free(versions[i].pre_ids);
                free(versions[i].pre_is_num);
            }
        }
        free(versions);
    }
    printf("invalid %d\n", invalid_count);

    return 0;
}

