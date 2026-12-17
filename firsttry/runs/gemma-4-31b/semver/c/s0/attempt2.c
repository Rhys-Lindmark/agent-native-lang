#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *full_text;
    char *major, *minor, *patch;
    char **pre_ids;
    int *pre_is_num;
    int pre_count;
    int original_index;
} Version;

int is_num_id(const char *s) {
    if (!s || *s == '\0') return 0;
    for (int i = 0; s[i]; i++) {
        if (!isdigit((unsigned char)s[i])) return 0;
    }
    return 1;
}

int compare_big_int(const char *s1, const char *s2) {
    int len1 = strlen(s1);
    int len2 = strlen(s2);
    if (len1 != len2) return len1 - len2;
    return strcmp(s1, s2);
}

int compare_versions(const void *a, const void *b) {
    const Version *v1 = (const Version *)a;
    const Version *v2 = (const Version *)b;

    int res = compare_big_int(v1->major, v2->major);
    if (res != 0) return res;
    res = compare_big_int(v1->minor, v2->minor);
    if (res != 0) return res;
    res = compare_big_int(v1->patch, v2->patch);
    if (res != 0) return res;

    if (v1->pre_count > 0 && v2->pre_count == 0) return -1;
    if (v1->pre_count == 0 && v2->pre_count > 0) return 1;
    if (v1->pre_count == 0 && v2->pre_count == 0) return 0;

    int min_ids = v1->pre_count < v2->pre_count ? v1->pre_count : v2->pre_count;
    for (int i = 0; i < min_ids; i++) {
        int n1 = v1->pre_is_num[i], n2 = v2->pre_is_num[i];
        if (n1 && n2) {
            int cmp = compare_big_int(v1->pre_ids[i], v2->pre_ids[i]);
            if (cmp != 0) return cmp;
        } else if (n1) return -1;
        else if (n2) return 1;
        else {
            int cmp = strcmp(v1->pre_ids[i], v2->pre_ids[i]);
            if (cmp != 0) return cmp;
        }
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
        char *major = work, *minor = NULL, *patch = NULL, *pre = NULL;

        char *p1 = strchr(major, '.');
        if (p1) {
            *p1 = 0; minor = p1 + 1;
            char *p2 = strchr(minor, '.');
            if (p2) {
                *p2 = 0; patch = p2 + 1;
                char *p3 = strpbrk(patch, "-+");
                if (p3) {
                    *p3 = 0;
                    if (*p3 == '-' || (p3[0] == '-' )) { /* handled by check below */ }
                }
            }
        }

        // Re-evaluating the split logic carefully
        char *s_major = work;
        char *s_minor = NULL, *s_patch = NULL, *s_pre = NULL;
        
        char *dot1 = strchr(s_major, '.');
        if (dot1) {
            *dot1 = 0; s_minor = dot1 + 1;
            char *dot2 = strchr(s_minor, '.');
            if (dot2) {
                *dot2 = 0; s_patch = dot2 + 1;
                char *dash = strchr(s_patch, '-');
                char *plus = strchr(s_patch, '+');
                char *split = (dash && plus) ? (dash < plus ? dash : plus) : (dash ? dash : plus);
                if (split) {
                    *split = 0;
                    if (*split == '-') s_pre = split + 1;
                    // If it was a '+', s_pre remains NULL
                }
                // Handle the case where s_pre might contain a '+' (BUILD part)
                if (s_pre) {
                    char *plus_in_pre = strchr(s_pre, '+');
                    if (plus_in_pre) *plus_in_pre = 0;
                }
            }
        }

        if (s_major && s_minor && s_patch && validate_decimal(s_major) && validate_decimal(s_minor) && validate_decimal(s_patch)) {
            if (s_pre) {
                char *pre_copy = strdup(s_pre);
                int ids = 0;
                for (char *t = pre_copy; *t; t++) if (*t == '.') ids++;
                
                char **ids_list = malloc((ids + 1) * sizeof(char *));
                int *is_num = malloc((ids + 1) * sizeof(int));
                int curr = 0;
                char *token = strtok(pre_copy, ".");
                while (token) {
                    if (!validate_pre_id(token)) { valid = 0; break; }
                    ids_list[curr] = strdup(token);
                    is_num[curr] = is_num_id(token);
                    curr++;
                    token = strtok(NULL, ".");
                }
                if (valid && curr == 0) valid = 0;
                if (valid) {
                    Version v = {strdup(line), strdup(s_major), strdup(s_minor), strdup(s_patch), ids_list, is_num, curr, v_count};
                    versions = realloc(versions, (v_count + 1) * sizeof(Version));
                    versions[v_count++] = v;
                } else {
                    for (int i = 0; i < curr; i++) free(ids_list[i]);
                    free(ids_list); free(is_num);
                }
                free(pre_copy);
            } else {
                Version v = {strdup(line), strdup(s_major), strdup(s_minor), strdup(s_patch), NULL, NULL, 0, v_count};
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
            free(versions[i].full_text); free(versions[i].major); free(versions[i].minor); free(versions[i].patch);
            if (versions[i].pre_ids) {
                for (int j = 0; j < versions[i].pre_count; j++) free(versions[i].pre_ids[j]);
                free(versions[i].pre_ids); free(versions[i].pre_is_num);
            }
        }
        free(versions);
    }
    printf("invalid %d\n", invalid_count);
    return 0;
}
