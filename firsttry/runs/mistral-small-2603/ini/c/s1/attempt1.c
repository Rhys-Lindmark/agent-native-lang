#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    char **keys;
    char **values;
    size_t count;
    size_t capacity;
} Section;

typedef struct {
    Section *sections;
    size_t count;
    size_t capacity;
} Config;

static bool is_valid_name(const char *name) {
    if (*name == '\0') return false;
    for (size_t i = 0; name[i]; i++) {
        char c = name[i];
        if (!(isalnum(c) || c == '_' || c == '.' || c == '-')) {
            return false;
        }
    }
    return true;
}

static char *trim(const char *s) {
    if (!s) return NULL;
    const char *start = s;
    while (*start && isspace((unsigned char)*start)) start++;
    const char *end = start + strlen(start);
    while (end > start && isspace((unsigned char)end[-1])) end--;
    size_t len = end - start;
    char *result = malloc(len + 1);
    if (!result) return NULL;
    memcpy(result, start, len);
    result[len] = '\0';
    return result;
}

static void free_config(Config *cfg) {
    for (size_t i = 0; i < cfg->count; i++) {
        for (size_t j = 0; j < cfg->sections[i].count; j++) {
            free(cfg->sections[i].keys[j]);
            free(cfg->sections[i].values[j]);
        }
        free(cfg->sections[i].keys);
        free(cfg->sections[i].values);
    }
    free(cfg->sections);
}

static bool add_section(Config *cfg, const char *name) {
    if (!is_valid_name(name)) return false;

    // Check if section already exists
    for (size_t i = 0; i < cfg->count; i++) {
        if (strcmp(cfg->sections[i].keys[0], name) == 0) {
            return true; // Just continue the existing section
        }
    }

    if (cfg->count >= cfg->capacity) {
        size_t new_cap = cfg->capacity ? cfg->capacity * 2 : 8;
        Section *new_sec = realloc(cfg->sections, new_cap * sizeof(Section));
        if (!new_sec) return false;
        cfg->sections = new_sec;
        cfg->capacity = new_cap;
    }

    Section *sec = &cfg->sections[cfg->count++];
    sec->keys = NULL;
    sec->values = NULL;
    sec->count = 0;
    sec->capacity = 0;

    char *name_copy = strdup(name);
    if (!name_copy) return false;

    if (sec->count >= sec->capacity) {
        size_t new_cap = sec->capacity ? sec->capacity * 2 : 4;
        char **new_keys = realloc(sec->keys, new_cap * sizeof(char *));
        char **new_vals = realloc(sec->values, new_cap * sizeof(char *));
        if (!new_keys || !new_vals) {
            free(name_copy);
            return false;
        }
        sec->keys = new_keys;
        sec->values = new_vals;
        sec->capacity = new_cap;
    }

    sec->keys[sec->count] = name_copy;
    sec->values[sec->count] = NULL;
    sec->count++;

    return true;
}

static bool add_entry(Config *cfg, const char *section, const char *key, const char *value) {
    if (!section || !key) return false;

    // Find the section
    size_t sec_idx = (size_t)-1;
    for (size_t i = 0; i < cfg->count; i++) {
        if (strcmp(cfg->sections[i].keys[0], section) == 0) {
            sec_idx = i;
            break;
        }
    }
    if (sec_idx == (size_t)-1) return false;

    Section *sec = &cfg->sections[sec_idx];

    // Check if key already exists
    for (size_t i = 0; i < sec->count; i++) {
        if (strcmp(sec->keys[i], key) == 0) {
            // Replace existing value
            char *val_copy = strdup(value ? value : "");
            if (!val_copy) return false;
            free(sec->values[i]);
            sec->values[i] = val_copy;
            return true;
        }
    }

    // Add new key-value pair
    if (sec->count >= sec->capacity) {
        size_t new_cap = sec->capacity ? sec->capacity * 2 : 4;
        char **new_keys = realloc(sec->keys, new_cap * sizeof(char *));
        char **new_vals = realloc(sec->values, new_cap * sizeof(char *));
        if (!new_keys || !new_vals) return false;
        sec->keys = new_keys;
        sec->values = new_vals;
        sec->capacity = new_cap;
    }

    char *key_copy = strdup(key);
    char *val_copy = strdup(value ? value : "");
    if (!key_copy || !val_copy) {
        free(key_copy);
        free(val_copy);
        return false;
    }

    sec->keys[sec->count] = key_copy;
    sec->values[sec->count] = val_copy;
    sec->count++;

    return true;
}

static int compare_strings(const void *a, const void *b) {
    return strcmp(*(const char **)a, *(const char **)b);
}

static void print_keys(const Section *sec) {
    if (sec->count <= 1) { // Only the section name itself
        printf("(none)\n");
        return;
    }

    // Sort keys (skip the first one which is the section name)
    qsort(sec->keys + 1, sec->count - 1, sizeof(char *), compare_strings);

    for (size_t i = 1; i < sec->count; i++) {
        if (i > 1) printf(" ");
        printf("%s", sec->keys[i]);
    }
    printf("\n");
}

static void process_query(const Config *cfg, const char *section, const char *key) {
    // Find the section
    size_t sec_idx = (size_t)-1;
    for (size_t i = 0; i < cfg->count; i++) {
        if (strcmp(cfg->sections[i].keys[0], section) == 0) {
            sec_idx = i;
            break;
        }
    }

    if (sec_idx == (size_t)-1) {
        printf("MISSING\n");
        return;
    }

    const Section *sec = &cfg->sections[sec_idx];

    // Find the key
    for (size_t i = 0; i < sec->count; i++) {
        if (strcmp(sec->keys[i], key) == 0) {
            printf("%s\n", sec->values[i] ? sec->values[i] : "");
            return;
        }
    }

    printf("MISSING\n");
}

int main(void) {
    Config cfg = {0};
    bool in_config = true;
    char *line = NULL;
    size_t len = 0;
    ssize_t read;
    int line_num = 0;
    bool error = false;

    while ((read = getline(&line, &len, stdin)) != -1) {
        line_num++;
        if (read == 0) continue;

        // Remove newline
        if (line[read - 1] == '\n') line[read - 1] = '\0';

        char *trimmed = trim(line);
        if (!trimmed) {
            error = true;
            fprintf(stderr, "ERR %d\n", line_num);
            break;
        }

        // Empty line or comment
        if (*trimmed == '\0' || *trimmed == ';' || *trimmed == '#') {
            free(trimmed);
            continue;
        }

        // Check for separator
        if (strcmp(trimmed, "---") == 0) {
            free(trimmed);
            in_config = false;
            continue;
        }

        if (in_config) {
            // Check for section header
            if (trimmed[0] == '[' && trimmed[strlen(trimmed) - 1] == ']') {
                char *name = trim(trimmed + 1);
                if (!name || !is_valid_name(name)) {
                    free(trimmed);
                    free(name);
                    error = true;
                    fprintf(stderr, "ERR %d\n", line_num);
                    break;
                }
                if (!add_section(&cfg, name)) {
                    free(trimmed);
                    free(name);
                    error = true;
                    fprintf(stderr, "ERR %d\n", line_num);
                    break;
                }
                free(name);
            } else {
                // Check for entry
                char *eq = strchr(trimmed, '=');
                if (!eq) {
                    error = true;
                    fprintf(stderr, "ERR %d\n", line_num);
                    free(trimmed);
                    break;
                }

                // Check if we have any sections
                if (cfg.count == 0) {
                    error = true;
                    fprintf(stderr, "ERR %d\n", line_num);
                    free(trimmed);
                    break;
                }

                *eq = '\0';
                char *key = trim(trimmed);
                char *value = trim(eq + 1);

                if (!key || !is_valid_name(key)) {
                    free(trimmed);
                    free(key);
                    free(value);
                    error = true;
                    fprintf(stderr, "ERR %d\n", line_num);
                    break;
                }

                if (!add_entry(&cfg, cfg.sections[cfg.count - 1].keys[0], key, value)) {
                    free(trimmed);
                    free(key);
                    free(value);
                    error = true;
                    fprintf(stderr, "ERR %d\n", line_num);
                    break;
                }

                free(key);
                free(value);
            }
        } else {
            // Query processing
            char *copy = strdup(trimmed);
            if (!copy) {
                error = true;
                fprintf(stderr, "ERR %d\n", line_num);
                free(trimmed);
                break;
            }

            char *saveptr = NULL;
            char *cmd = strtok_r(copy, " ", &saveptr);
            if (!cmd) {
                free(copy);
                free(trimmed);
                continue;
            }

            if (strcmp(cmd, "GET") == 0) {
                char *section = strtok_r(NULL, " ", &saveptr);
                char *key = strtok_r(NULL, " ", &saveptr);
                if (section && key) {
                    process_query(&cfg, section, key);
                }
            } else if (strcmp(cmd, "KEYS") == 0) {
                char *section = strtok_r(NULL, " ", &saveptr);
                if (section) {
                    // Find the section
                    size_t sec_idx = (size_t)-1;
                    for (size_t i = 0; i < cfg.count; i++) {
                        if (strcmp(cfg.sections[i].keys[0], section) == 0) {
                            sec_idx = i;
                            break;
                        }
                    }
                    if (sec_idx != (size_t)-1) {
                        print_keys(&cfg.sections[sec_idx]);
                    } else {
                        printf("MISSING\n");
                    }
                }
            }

            free(copy);
            free(trimmed);
            // Don't break the loop, we might have more queries
            continue;
        }

        free(trimmed);
    }

    free(line);
    free_config(&cfg);

    if (error) {
        return 0;
    }

    return 0;
}
