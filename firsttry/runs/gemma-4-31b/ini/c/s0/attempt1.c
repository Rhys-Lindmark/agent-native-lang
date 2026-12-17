#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_LINE 4096

typedef struct Entry {
    char *key;
    char *value;
    struct Entry *next;
} Entry;

typedef struct Section {
    char *name;
    Entry *entries;
    struct Section *next;
} Section;

char *trim(char *s) {
    while (*s && isspace((unsigned char)*s)) s++;
    if (*s == 0) return s;
    char *end = s + strlen(s) - 1;
    while (end > s && isspace((unsigned char)*end)) end--;
    *(end + 1) = '\0';
    return s;
}

int is_valid_name(const char *s) {
    if (!s || *s == '\0') return 0;
    for (int i = 0; s[i]; i++) {
        char c = s[i];
        if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || 
              (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-')) {
            return 0;
        }
    }
    return 1;
}

Section *find_section(Section *head, const char *name) {
    while (head) {
        if (strcmp(head->name, name) == 0) return head;
        head = head->next;
    }
    return NULL;
}

int compare_keys(const void *a, const void *b) {
    return strcmp(*(const char **)a, *(const char **)b);
}

int main() {
    char line[MAX_LINE];
    Section *sections = NULL;
    Section *current_section = NULL;
    int line_num = 0;
    int parsing_config = 1;

    while (fgets(line, sizeof(line), stdin)) {
        line_num++;
        if (!parsing_config) {
            char cmd[16], sname[MAX_LINE], kname[MAX_LINE];
            if (sscanf(line, "%15s %4095s %4095s", cmd, sname, kname) >= 2) {
                if (strcmp(cmd, "GET") == 0) {
                    Section *sec = find_section(sections, sname);
                    if (!sec) {
                        printf("MISSING\n");
                    } else {
                        Entry *e = sec->entries;
                        while (e) {
                            if (strcmp(e->key, kname) == 0) {
                                printf("%s\n", e->value);
                                goto next_query;
                            }
                            e = e->next;
                        }
                        printf("MISSING\n");
                    }
                } else if (strcmp(cmd, "KEYS") == 0) {
                    Section *sec = find_section(sections, sname);
                    if (!sec) {
                        printf("MISSING\n");
                    } else if (!sec->entries) {
                        printf("(none)\n");
                    } else {
                        int count = 0;
                        for (Entry *e = sec->entries; e; e = e->next) count++;
                        char **keys = malloc(count * sizeof(char *));
                        int i = 0;
                        for (Entry *e = sec->entries; e; e = e->next) keys[i++] = e->key;
                        qsort(keys, count, sizeof(char *), compare_keys);
                        for (i = 0; i < count; i++) {
                            printf("%s%s", keys[i], (i == count - 1) ? "" : " ");
                        }
                        printf("\n");
                        free(keys);
                    }
                }
            }
            next_query:;
            continue;
        }

        char *trimmed = trim(line);
        if (*trimmed == '\0') continue;
        if (*trimmed == ';' || *trimmed == '#') continue;

        if (trimmed[0] == '[') {
            char *end = strchr(trimmed, ']');
            if (!end || *(end + 1) != '\0') {
                printf("ERR %d\n", line_num);
                return 0;
            }
            *end = '\0';
            char *name = trim(trimmed + 1);
            if (!is_valid_name(name)) {
                printf("ERR %d\n", line_num);
                return 0;
            }
            Section *sec = find_section(sections, name);
            if (sec) {
                current_section = sec;
            } else {
                Section *new_sec = malloc(sizeof(Section));
                new_sec->name = strdup(name);
                new_sec->entries = NULL;
                new_sec->next = sections;
                sections = new_sec;
                current_section = new_sec;
            }
        } else {
            char *eq = strchr(trimmed, '=');
            if (!eq) {
                if (strcmp(trimmed, "---") == 0) {
                    parsing_config = 0;
                    continue;
                }
                printf("ERR %d\n", line_num);
                return 0;
            }
            if (!current_section) {
                printf("ERR %d\n", line_num);
                return 0;
            }
            *eq = '\0';
            char *key = trim(trimmed);
            char *val = trim(eq + 1);
            if (!is_valid_name(key)) {
                printf("ERR %d\n", line_num);
                return 0;
            }
            Entry *e = current_section->entries;
            while (e) {
                if (strcmp(e->key, key) == 0) {
                    free(e->value);
                    e->value = strdup(val);
                    goto next_line;
                }
                e = e->next;
            }
            Entry *new_e = malloc(sizeof(Entry));
            new_e->key = strdup(key);
            new_e->value = strdup(val);
            new_e->next = current_section->entries;
            current_section->entries = new_e;
        }
        next_line:;
    }

    return 0;
}
