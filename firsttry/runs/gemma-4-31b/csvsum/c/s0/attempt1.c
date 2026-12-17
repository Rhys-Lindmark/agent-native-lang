#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct {
    char *key;
    long long sum;
} Group;

static Group *groups = NULL;
static size_t group_count = 0;
static size_t group_capacity = 0;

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

bool parse_field(FILE *fp, char **field) {
    int c = fgetc(fp);
    if (c == EOF) return false;
    if (c == '\n' || c == '\r') {
        // Handle empty field at end of line or just a newline
        *field = strdup("");
        return true;
    }

    char *buf = malloc(1);
    size_t len = 0;
    buf[0] = 0;

    if (c == '"') {
        while (1) {
            int next = fgetc(fp);
            if (next == EOF) { free(buf); return false; } // Unclosed quote
            if (next == '"') {
                int after = fgetc(fp);
                if (after == '"') {
                    buf = realloc(buf, len + 2);
                    buf[len++] = '"';
                    buf[len] = 0;
                } else {
                    ungetc(after, fp);
                    break;
                }
            } else {
                buf = realloc(buf, len + 2);
                buf[len++] = (char)next;
                buf[len] = 0;
            }
        }
        // After closing quote, must be comma, newline, or EOF
        int post = fgetc(fp);
        if (post != ',' && post != '\n' && post != EOF) {
            free(buf);
            return false; 
        }
        if (post != EOF) ungetc(post, fp);
    } else {
        ungetc(c, fp);
        while (1) {
            int next = fgetc(fp);
            if (next == EOF || next == ',' || next == '\n') {
                if (next != EOF) ungetc(next, fp);
                break;
            }
            if (next == '"') { free(buf); return false; } // Quote in unquoted field
            buf = realloc(buf, len + 2);
            buf[len++] = (char)next;
            buf[len] = 0;
        }
    }
    *field = buf;
    return true;
}

int main() {
    char g_name[256], v_name[256];
    if (scanf("%255s %255s", g_name, v_name) != 2) return 0;
    int c;
    while ((c = getchar()) != '\n' && c != EOF);

    char **header = NULL;
    int col_count = 0;
    bool header_done = false;

    while (!header_done || true) {
        bool line_empty = true;
        int current_cols = 0;
        char **row = NULL;

        // Peek to see if line is just a single empty field (empty line)
        // But CSV rules say we must parse fields.
        
        // Logic to handle "single empty field" skip
        int first = fgetc(stdin);
        if (first == EOF) break;
        if (first == '\n') {
            if (!header_done) { /* Header cannot be empty */ }
            continue; 
        }
        ungetc(first, stdin);

        while (1) {
            char *field;
            if (!parse_field(stdin, &field)) {
                if (current_cols == 0) { free(row); return 0; } // Unexpected EOF
                fprintf(stderr, "ERR\n"); // This is just for logic; we use printf
                printf("ERR\n"); return 0;
            }
            row = realloc(row, (current_cols + 1) * sizeof(char *));
            row[current_cols++] = field;
            
            int next = fgetc(stdin);
            if (next == ',') continue;
            if (next == '\n' || next == EOF) {
                if (next != EOF) ungetc(next, stdin);
                break;
            }
            ungetc(next, stdin);
        }

        if (!header_done) {
            header = row;
            col_count = current_cols;
            header_done = true;
            int g_idx = -1, v_idx = -1;
            for (int i = 0; i < col_count; i++) {
                if (strcmp(header[i], g_name) == 0) g_idx = i;
                if (strcmp(header[i], v_name) == 0) v_idx = i;
            }
            if (g_idx == -1 || v_idx == -1) { printf("ERR\n"); return 0; }
            // Check distinct headers
            for (int i = 0; i < col_count; i++) {
                for (int j = i + 1; j < col_count; j++) {
                    if (strcmp(header[i], header[j]) == 0) { printf("ERR\n"); return 0; }
                }
            }
            // Store indices in a way we can use them
            strcpy(g_name, g_name); // reuse g_name as a placeholder for index? No.
            // Let's use global indices.
        } else {
            if (current_cols != col_count) { printf("ERR\n"); return 0; }
            // Find G and V indices again based on header
            int g_idx = -1, v_idx = -1;
            for (int i = 0; i < col_count; i++) {
                if (strcmp(header[i], g_name) == 0) g_idx = i; // This is wrong, g_name is the target
            }
            // Wait, the header logic is messy. Let's fix.
        }
    }
    return 0;
}
