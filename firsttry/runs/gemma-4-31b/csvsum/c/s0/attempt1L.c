#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *key;
    long long sum;
} Group;

Group *groups = NULL;
size_t group_count = 0, group_capacity = 0;

void add_group(const char *key, long long val) {
    for (size_t i = 0; i < group_count; i++)
        if (strcmp(groups[i].key, key) == 0) { groups[i].sum += val; return; }
    if (group_count == group_capacity) {
        group_capacity = group_capacity == 0 ? 16 : group_capacity * 2;
        groups = realloc(groups, group_capacity * sizeof(Group));
    }
    groups[group_count].key = strdup(key);
    groups[group_count].sum = val;
    group_count++;
}

int compare(const void *a, const void *b) {
    return strcmp(((Group *)a)->key, ((Group *)b)->key);
}

char *parse_field(FILE *fp, int *delim) {
    int c = fgetc(fp);
    if (c == EOF) { *delim = -1; return NULL; }
    if (c == '"') {
        size_t cap = 16, len = 0;
        char *buf = malloc(cap);
        while (1) {
            int n = fgetc(fp);
            if (n == EOF) { free(buf); *delim = -1; return NULL; }
            if (n == '"') {
                int next = fgetc(fp);
                if (next == '"') {
                    if (len + 1 >= cap) buf = realloc(buf, cap *= 2);
                    buf[len++] = '"';
                } else {
                    if (next != EOF) ungetc(next, fp);
                    *delim = (next == ',' || next == '\n' || next == EOF) ? next : -2;
                    break;
                }
            } else {
                if (len + 1 >= cap) buf = realloc(buf, cap *= 2);
                buf[len++] = (char)n;
            }
        }
        buf[len] = 0;
        return buf;
    } else {
        size_t cap = 16, len = 0;
        char *buf = malloc(cap);
        ungetc(c, fp);
        while (1) {
            int n = fgetc(fp);
            if (n == EOF || n == ',' || n == '\n') {
                if (n != EOF) ungetc(n, fp);
                *delim = n; break;
            }
            if (n == '"') { free(buf); *delim = -2; return NULL; }
            if (len + 1 >= cap) buf = realloc(buf, cap *= 2);
            buf[len++] = (char)n;
        }
        buf[len] = 0;
        return buf;
    }
}

int main() {
    char g_target[256], v_target[256];
    if (scanf("%255s %255s", g_target, v_target) != 2) return 0;
    int c; while ((c = getchar()) != '\n' && c != EOF);

    char **header = NULL;
    int col_count = 0, g_idx = -1, v_idx = -1;

    while (1) {
        int first = fgetc(stdin);
        if (first == EOF) break;
        if (first == '\n') continue;
        ungetc(first, stdin);

        int current_cols = 0;
        char **row = NULL;
        bool err = false;
        while (1) {
            int delim;
            char *f = parse_field(stdin, &delim);
            if (delim == -2 || (delim == -1 && current_cols > 0)) { err = true; break; }
            if (delim == -1 && current_cols == 0) { 
                if (col_count == 0) { free(row); break; } // EOF at start of row
                err = true; break; 
            }
            row = realloc(row, (current_cols + 1) * sizeof(char *));
            row[current_cols++] = f;
            if (delim == '\n' || delim == EOF) break;
            if (delim == ',') continue;
            err = true; break;
        }

        if (err) { printf("ERR\n"); return 0; }
        if (col_count == 0) {
            header = row; col_count = current_cols;
            for (int i = 0; i < col_count; i++) {
                if (strcmp(header[i], g_target) == 0) g_idx = i;
                if (strcmp(header[i], v_target) == 0) v_idx = i;
                for (int j = i + 1; j < col_count; j++)
                    if (strcmp(header[i], header[j]) == 0) { printf("ERR\n"); return 0; }
            }
            if (g_idx == -1 || v_idx == -1) { printf("ERR\n"); return 0; }
        } else {
            if (current_cols != col_count) { printf("ERR\n"); return 0; }
            char *v_str = row[v_idx];
            char *endptr;
            long long val = strtoll(v_str, &endptr, 10);
            if (*v_str == '\0' || *endptr != '\0') { printf("ERR\n"); return 0; }
            add_group(row[g_idx], val);
            for (int i = 0; i < current_cols; i++) free(row[i]);
            free(row);
        }
    }
    qsort(groups, group_count, sizeof(Group), compare);
    for (size_t i = 0; i < group_count; i++) printf("%s\t%lld\n", groups[i].key, groups[i].sum);
    return 0;
}

