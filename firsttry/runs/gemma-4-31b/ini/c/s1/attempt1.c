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

Section *sections_head = NULL;

char *trim(char *s) {
    while (*s && isspace((unsigned char)*s)) s++;
    if (*s == 0) return s;
    char *end = s + strlen(s) - 1;
    while (end > s && isspace((unsigned char)*end)) end--;
    *(end + 1) = 0;
    return s;
}

int is_valid_name(const char *s) {
    if (!s || *s == 0) return 0;
    while (*s) {
        if (!isalnum((unsigned char)*s) && *s != '_' && *s != '.' && *s != '-') return 0;
        s++;
    }
    return 1;
}

Section *find_section(const char *name) {
    Section *curr = sections_head;
    while (curr) {
        if (strcmp(curr->name, name) == 0) return curr;
        curr = curr->next;
    }
    return NULL;
}

void add_entry(Section *sec, const char *key, const char *val) {
    Entry *curr = sec->entries;
    while (curr) {
        if (strcmp(curr->key, key) == 0) {
            free(curr->value);
            curr->value = strdup(val);
            return;
        }
        curr = curr->next;
    }
    Entry *new_e = malloc(sizeof(Entry));
    new_e->key = strdup(key);
    new_e->value = strdup(val);
    new_e->next = sec->entries;
    sec->entries = new_e;
}

int compare_keys(const void *a, const void *b) {
    return strcmp(*(char **)a, *(char **)b);
}

int main() {
    char line[MAX_LINE];
    int line_num = 0;
    Section *current_section = NULL;
    int parsing_config = 1;

    while (fgets(line, sizeof(line), stdin)) {
        line_num++;
        line[strcspn(line, "\r\n")] = 0;

        if (parsing_config) {
            char raw_copy[MAX_LINE];
            strcpy(raw_copy, line);
            char *t = trim(line);
            if (*t == 0 || *t == ';' || *t == '#') continue;
            if (strcmp(t, "---") == 0) {
                parsing_config = 0;
                continue;
            }
            if (*t == '[') {
                char *end = strchr(t, ']');
                if (!end) { printf("ERR %d\n", line_num); return 0; }
                *end = 0;
                char *name = trim(t + 1);
                if (!is_valid_name(name)) { printf("ERR %d\n", line_num); return 0; }
                Section *sec = find_section(name);
                if (!sec) {
                    sec = malloc(sizeof(Section));
                    sec->name = strdup(name);
                    sec->entries = NULL;
                    sec->next = sections_head;
                    sections_head = sec;
                }
                current_section = sec;
            } else {
                char *eq = strchr(t, '=');
                if (!eq) { printf("ERR %d\n", line_num); return 0; }
                *eq = 0;
                char *key = trim(t);
                char *val = trim(eq + 1);
                if (!is_valid_name(key) || !current_section) {
                    printf("ERR %d\n", line_num);
                    return 0;
                }
                add_entry(current_section, key, val);
            }
        } else {
            char cmd[16], sname[256], kname[256];
            if (sscanf(line, "%s %s %s", cmd, sname, kname) >= 2) {
                if (strcmp(cmd, "GET") == 0) {
                    Section *sec = find_section(sname);
                    if (!sec) { printf("MISSING\n"); } else {
                        Entry *e = sec->entries;
                        char *found = NULL;
                        while (e) {
                            if (strcmp(e->key, kname) == 0) { found = e->value; break; }
                            e = e->next;
                        }
                        if (found) printf("%s\n", found); else printf("MISSING\n");
                    }
                } else if (strcmp(cmd, "KEYS") == 0) {
                    Section *sec = find_section(sname);
                    if (!sec) { printf("MISSING\n"); } else if (!sec->entries) {
                        printf("(none)\n");
                    } else {
                        int count = 0;
                        for (Entry *e = sec->entries; e; e = e->next) count++;
                        char **keys = malloc(count * sizeof(char *));
                        int idx = 0;
                        for (Entry *e = sec->entries; e; e = e->next) keys[idx++] = e->key;
                        qsort(keys, count, sizeof(char *), compare_keys);
                        for (int i = 0; i < count; i++) printf("%s%s", keys[i], i == count - 1 ? "" : " ");
                        printf("\n");
                        free(keys);
                    }
                }
            }
        }
    }
    return 0;
}

