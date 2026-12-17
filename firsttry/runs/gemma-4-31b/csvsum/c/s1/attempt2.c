#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct {
    char *key;
    long long sum;
} Group;

Group *groups = NULL;
size_t group_count = 0;
size_t group_capacity = 0;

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

void fail() {
    printf("ERR\n");
    exit(0);
}

char *parse_field(FILE *fp, int *fields_count) {
    static char buf[65536]; 
    size_t len = 0;
    int c = fgetc(fp);
    if (c == EOF) return NULL;

    if (c == '"') {
        while (1) {
            c = fgetc(fp);
            if (c == EOF) { fail(); }
            if (c == '"') {
                int next = fgetc(fp);
                if (next == '"') {
                    buf[len++] = '"';
                } else {
                    if (next != ',' && next != '\n' && next != EOF) fail();
                    ungetc(next, fp);
                    break;
                }
            } else {
                buf[len++] = (char)c;
            }
        }
    } else {
        while (c != ',' && c != '\n' && c != EOF) {
            if (c == '"') fail();
            buf[len++] = (char)c;
            c = fgetc(fp);
        }
    }
    buf[len] = '\0';
    (*fields_count)++;
    return buf;
}

int main() {
    char g_name[256], v_name[256];
    if (scanf("%255s %255s", g_name, v_name) != 2) return 0;
    int c;
    c = getchar(); 
    while (c != '\n' && c != EOF) c = getchar();

    int g_idx = -1, v_idx = -1;
    int header_cols = 0;
    
    while (1) {
        char *f = parse_field(stdin, &header_cols);
        if (!f) break;
        if (strcmp(f, g_name) == 0) {
            if (g_idx != -1) fail();
            g_idx = header_cols - 1;
        }
        if (strcmp(f, v_name) == 0) {
            if (v_idx != -1) fail();
            v_idx = header_cols - 1;
        }
        int next = fgetc(stdin);
        if (next == '\n' || next == EOF) {
            if (next != EOF) ungetc(next, stdin);
            break;
        }
        if (next != ',') fail();
    }
    if (g_idx == -1 || v_idx == -1) fail();

    while (1) {
        int current_cols = 0;
        char *g_val = NULL;
        char *v_val = NULL;
        bool empty_line = true;
        int line_end_char = 0;

        while (1) {
            int prev = fgetc(stdin);
            if (prev == EOF) {
                line_end_char = EOF;
                break;
            }
            if (prev == '\n') {
                line_end_char = '\n';
                break;
            }
            ungetc(prev, stdin);

            char *f = parse_field(stdin, &current_cols);
            if (f) {
                empty_line = false;
                if (current_cols - 1 == g_idx) g_val = f;
                if (current_cols - 1 == v_idx) v_val = f;
            }

            int next = fgetc(stdin);
            if (next == '\n' || next == EOF) {
                line_end_char = next;
                if (next != EOF) ungetc(next, stdin);
                break;
            }
            if (next != ',') fail();
        }

        if (line_end_char == EOF && empty_line) break;
        if (empty_line) {
            if (line_end_char == EOF) break;
            continue;
        }
        if (current_cols != header_cols) fail();
        if (!v_val) fail();

        char *endptr;
        long long val = strtoll(v_val, &endptr, 10);
        if (*endptr != '\0') fail();
        
        add_group(g_val, val);

        if (line_end_char == EOF) break;
    }

    qsort(groups, group_count, sizeof(Group), compare_groups);
    for (size_t i = 0; i < group_count; i++) {
        printf("%s\t%lld\n", groups[i].key, groups[i].sum);
        free(groups[i].key);
    }
    free(groups);

    return 0;
}
