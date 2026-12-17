#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <errno.h>

typedef struct {
    char *key;
    long long sum;
} Group;

Group *groups = NULL;
size_t group_count = 0, group_capacity = 0;

void add_group(const char *key, long long val) {
    for (size_t i = 0; i < group_count; i++) {
        if (strcmp(groups[i].key, key) == 0) {
            groups[i].sum += val;
            return;
        }
    }
    if (group_count == group_capacity) {
        group_capacity = group_capacity == 0 ? 16 : group_capacity * 2;
        groups = realloc(groups, group_capacity * sizeof(Group));
    }
    groups[group_count].key = strdup(key);
    groups[group_count].sum = val;
    group_count++;
}

int compare_groups(const void *a, const void *b) {
    return strcmp(((Group *)a)->key, ((Group *)b)->key);
}

char *parse_field(FILE *fp, int *delim) {
    int c = fgetc(fp);
    if (c == EOF) { *delim = EOF; return NULL; }
    
    size_t cap = 16, len = 0;
    char *buf = malloc(cap);
    
    if (c == '"') {
        while (1) {
            int n = fgetc(fp);
            if (n == EOF) { free(buf); *delim = -2; return NULL; }
            if (n == '"') {
                int next = fgetc(fp);
                if (next == '"') {
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '"';
                } else {
                    if (next != EOF) ungetc(next, fp);
                    *delim = next; 
                    // Check valid closing quote: followed by comma, newline or EOF
                    if (next != ',' && next != '\n' && next != EOF) {
                        free(buf); *delim = -2; return NULL;
                    }
                    break;
                }
            } else {
                if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                buf[len++] = (char)n;
            }
        }
    } else {
        ungetc(c, fp);
        while (1) {
            int n = fgetc(fp);
            if (n == EOF || n == ',' || n == '\n') {
                *delim = n;
                break;
            }
            if (n == '"') { free(buf); *delim = -2; return NULL; }
            if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
            buf[len++] = (char)n;
        }
    }
    buf[len] = 0;
    return buf;
}

int main() {
    char g_target[256], v_target[256];
    if (scanf("%255s %255s", g_target, v_target) != 2) return 0;
    int c;
    while ((c = getchar()) != '\n' && c != EOF);

    char **header = NULL;
    int col_count = 0, g_idx = -1, v_idx = -1;
    bool header_set = false;

    while (1) {
        int first = fgetc(stdin);
        if (first == EOF) break;
        if (first == '\n') continue;
        ungetc(first, stdin);

        int current_cols = 0;
        char **row = NULL;
        bool row_err = false;
        bool eof_reached = false;

        while (1) {
            int delim;
            char *f = parse_field(stdin, &delim);
            if (delim == -2) { row_err = true; break; }
            if (delim == EOF) {
                if (f == NULL && current_cols == 0) { eof_reached = true; break; }
                if (f == NULL) { row_err = true; break; }
                row = realloc(row, (current_cols + 1) * sizeof(char *));
                row[current_cols++] = f;
                break;
            }
            
            row = realloc(row, (current_cols + 1) * sizeof(char *));
            row[current_cols++] = f;
            if (delim == '\n') break;
            if (delim == ',') continue;
            row_err = true; break;
        }

        if (eof_reached && current_cols == 0) {
            free(row); break;
        }
        if (row_err) {
            if (row) { for(int i=0; i<current_cols; i++) free(row[i]); free(row); }
            printf("ERR\n"); return 0;
        }

        if (!header_set) {
            header = row;
            col_count = current_cols;
            for (int i = 0; i < col_count; i++) {
                if (strcmp(header[i], g_target) == 0) g_idx = i;
                if (strcmp(header[i], v_target) == 0) v_idx = i;
                for (int j = i + 1; j < col_count; j++) {
                    if (strcmp(header[i], header[j]) == 0) { printf("ERR\n"); return 0; }
                }
            }
            if (g_idx == -1 || v_idx == -1) { printf("ERR\n"); return 0; }
            header_set = true;
        } else {
            if (current_cols != col_count) {
                for(int i=0; i<current_cols; i++) free(row[i]); free(row);
                printf("ERR\n"); return 0;
            }
            char *v_str = row[v_idx];
            char *endptr;
            errno = 0;
            long long val = strtoll(v_str, &endptr, 10);
            if (errno == ERANGE || *v_str == '\0' || *endptr != '\0') {
                for(int i=0; i<current_cols; i++) free(row[i]); free(row);
                printf("ERR\n"); return 0;
            }
            add_group(row[g_idx], val);
            for (int i = 0; i < current_cols; i++) free(row[i]);
            free(row);
        }
    }

    qsort(groups, group_count, sizeof(Group), compare_groups);
    for (size_t i = 0; i < group_count; i++) {
        printf("%s\t%lld\n", groups[i].key, groups[i].sum);
    }

    return 0;
}
