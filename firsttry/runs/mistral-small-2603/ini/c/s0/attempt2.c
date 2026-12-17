#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>

#define MAX_LINE 1024
#define MAX_SECTIONS 1024
#define MAX_KEYS_PER_SECTION 1024

typedef struct {
    char *key;
    char *value;
} KeyValue;

typedef struct {
    char *name;
    KeyValue *keys;
    int num_keys;
    int capacity;
} Section;

Section *sections = NULL;
int num_sections = 0;
int capacity_sections = 0;

int is_valid_name(const char *name) {
    if (name == NULL || *name == '\0') return 0;
    for (int i = 0; name[i] != '\0'; i++) {
        char c = name[i];
        if (!(isalnum(c) || c == '_' || c == '.' || c == '-')) {
            return 0;
        }
    }
    return 1;
}

Section *find_section(const char *name) {
    for (int i = 0; i < num_sections; i++) {
        if (strcmp(sections[i].name, name) == 0) {
            return &sections[i];
        }
    }
    return NULL;
}

void add_key_value(Section *section, const char *key, const char *value) {
    for (int i = 0; i < section->num_keys; i++) {
        if (strcmp(section->keys[i].key, key) == 0) {
            free(section->keys[i].value);
            section->keys[i].value = strdup(value);
            return;
        }
    }

    if (section->num_keys >= section->capacity) {
        section->capacity = section->capacity ? section->capacity * 2 : 4;
        section->keys = realloc(section->keys, section->capacity * sizeof(KeyValue));
    }

    section->keys[section->num_keys].key = strdup(key);
    section->keys[section->num_keys].value = strdup(value);
    section->num_keys++;
}

int process_config_line(const char *line, int line_number) {
    char *trimmed = strdup(line);
    char *start = trimmed;
    while (isspace((unsigned char)*start)) start++;
    char *end = start + strlen(start) - 1;
    while (end >= start && isspace((unsigned char)*end)) end--;
    *(end + 1) = '\0';

    if (*start == '\0') {
        free(trimmed);
        return 0;
    }

    if (*start == ';' || *start == '#') {
        free(trimmed);
        return 0;
    }

    if (start[0] == '[' && end > start && end[-1] == ']') {
        end[-1] = '\0';
        char *section_name = start + 1;
        if (!is_valid_name(section_name)) {
            free(trimmed);
            return line_number;
        }

        Section *section = find_section(section_name);
        if (section == NULL) {
            if (num_sections >= capacity_sections) {
                capacity_sections = capacity_sections ? capacity_sections * 2 : 4;
                sections = realloc(sections, capacity_sections * sizeof(Section));
            }
            section = &sections[num_sections];
            section->name = strdup(section_name);
            section->keys = NULL;
            section->num_keys = 0;
            section->capacity = 0;
            num_sections++;
        }
        free(trimmed);
        return 0;
    }

    char *eq = strchr(start, '=');
    if (eq == NULL) {
        free(trimmed);
        return line_number;
    }

    *eq = '\0';
    char *key = start;
    char *value = eq + 1;

    while (isspace((unsigned char)*key)) key++;
    char *key_end = key + strlen(key) - 1;
    while (key_end >= key && isspace((unsigned char)*key_end)) key_end--;
    *(key_end + 1) = '\0';

    while (isspace((unsigned char)*value)) value++;
    char *value_end = value + strlen(value) - 1;
    while (value_end >= value && isspace((unsigned char)*value_end)) value_end--;
    *(value_end + 1) = '\0';

    if (!is_valid_name(key)) {
        free(trimmed);
        return line_number;
    }

    if (num_sections == 0) {
        free(trimmed);
        return line_number;
    }

    add_key_value(&sections[num_sections - 1], key, value);
    free(trimmed);
    return 0;
}

void process_query(const char *query) {
    char *copy = strdup(query);
    char *cmd = strtok(copy, " ");
    if (cmd == NULL) {
        free(copy);
        return;
    }

    if (strcmp(cmd, "GET") == 0) {
        char *section_name = strtok(NULL, " ");
        char *key = strtok(NULL, " ");
        if (section_name == NULL || key == NULL) {
            free(copy);
            return;
        }

        Section *section = find_section(section_name);
        if (section == NULL) {
            printf("MISSING\n");
            free(copy);
            return;
        }

        for (int i = 0; i < section->num_keys; i++) {
            if (strcmp(section->keys[i].key, key) == 0) {
                printf("%s\n", section->keys[i].value);
                free(copy);
                return;
            }
        }
        printf("MISSING\n");
    } else if (strcmp(cmd, "KEYS") == 0) {
        char *section_name = strtok(NULL, " ");
        if (section_name == NULL) {
            free(copy);
            return;
        }

        Section *section = find_section(section_name);
        if (section == NULL) {
            printf("MISSING\n");
            free(copy);
            return;
        }

        if (section->num_keys == 0) {
            printf("(none)\n");
            free(copy);
            return;
        }

        const char **keys = malloc(section->num_keys * sizeof(const char *));
        for (int i = 0; i < section->num_keys; i++) {
            keys[i] = section->keys[i].key;
        }

        for (int i = 0; i < section->num_keys - 1; i++) {
            for (int j = 0; j < section->num_keys - i - 1; j++) {
                if (strcmp(keys[j], keys[j + 1]) > 0) {
                    const char *tmp = keys[j];
                    keys[j] = keys[j + 1];
                    keys[j + 1] = tmp;
                }
            }
        }

        for (int i = 0; i < section->num_keys; i++) {
            if (i > 0) printf(" ");
            printf("%s", keys[i]);
        }
        printf("\n");
        free(keys);
    }
    free(copy);
}

int main() {
    char line[MAX_LINE];
    int line_number = 0;
    int separator_found = 0;
    int error_line = 0;

    while (fgets(line, sizeof(line), stdin) != NULL) {
        line_number++;
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') {
            line[len - 1] = '\0';
        }

        if (!separator_found && strcmp(line, "---") == 0) {
            separator_found = 1;
            continue;
        }

        if (!separator_found) {
            int err = process_config_line(line, line_number);
            if (err) {
                error_line = err;
                break;
            }
        } else {
            process_query(line);
        }
    }

    if (error_line) {
        printf("ERR %d\n", error_line);
    }

    for (int i = 0; i < num_sections; i++) {
        free(sections[i].name);
        for (int j = 0; j < sections[i].num_keys; j++) {
            free(sections[i].keys[j].key);
            free(sections[i].keys[j].value);
        }
        free(sections[i].keys);
    }
    free(sections);

    return 0;
}
