#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <errno.h>

typedef struct {
    char *key;
    long value;
} GroupSum;

static int compare_strings(const void *a, const void *b) {
    const char *str1 = *(const char **)a;
    const char *str2 = *(const char **)b;
    return strcmp(str1, str2);
}

static bool parse_csv_line(const char *input, char ***fields, size_t *num_fields) {
    size_t capacity = 8;
    *fields = malloc(capacity * sizeof(char *));
    if (!*fields) return false;

    *num_fields = 0;
    const char *p = input;
    bool in_quotes = false;

    while (*p) {
        // Skip leading whitespace (except inside quotes)
        if (!in_quotes && isspace((unsigned char)*p)) {
            p++;
            continue;
        }

        // Allocate new field
        if (*num_fields >= capacity) {
            capacity *= 2;
            char **new_fields = realloc(*fields, capacity * sizeof(char *));
            if (!new_fields) {
                free(*fields);
                return false;
            }
            *fields = new_fields;
        }

        size_t field_capacity = 32;
        char *field = malloc(field_capacity);
        if (!field) {
            free(*fields);
            return false;
        }
        size_t field_len = 0;

        // Parse field
        while (*p) {
            if (in_quotes) {
                if (*p == '"') {
                    if (p[1] == '"') {
                        // Escaped quote
                        if (field_len + 1 >= field_capacity) {
                            field_capacity *= 2;
                            char *new_field = realloc(field, field_capacity);
                            if (!new_field) {
                                free(field);
                                free(*fields);
                                return false;
                            }
                            field = new_field;
                        }
                        field[field_len++] = '"';
                        p += 2;
                    } else {
                        // End of quoted field
                        in_quotes = false;
                        p++;
                        break;
                    }
                } else if (*p == '\n') {
                    // Invalid: newline inside quoted field
                    free(field);
                    free(*fields);
                    return false;
                } else {
                    // Regular character inside quotes
                    if (field_len + 1 >= field_capacity) {
                        field_capacity *= 2;
                        char *new_field = realloc(field, field_capacity);
                        if (!new_field) {
                            free(field);
                            free(*fields);
                            return false;
                        }
                        field = new_field;
                    }
                    field[field_len++] = *p++;
                }
            } else {
                if (*p == '"') {
                    // Start of quoted field
                    in_quotes = true;
                    p++;
                } else if (*p == ',') {
                    // End of unquoted field
                    p++;
                    break;
                } else if (*p == '\n') {
                    // End of record
                    p++;
                    break;
                } else {
                    // Regular character in unquoted field
                    if (field_len + 1 >= field_capacity) {
                        field_capacity *= 2;
                        char *new_field = realloc(field, field_capacity);
                        if (!new_field) {
                            free(field);
                            free(*fields);
                            return false;
                        }
                        field = new_field;
                    }
                    field[field_len++] = *p++;
                }
            }
        }

        // Terminate field
        if (field_len + 1 >= field_capacity) {
            field_capacity++;
            char *new_field = realloc(field, field_capacity);
            if (!new_field) {
                free(field);
                free(*fields);
                return false;
            }
            field = new_field;
        }
        field[field_len] = '\0';

        (*fields)[*num_fields] = field;
        (*num_fields)++;
    }

    return true;
}

static void free_fields(char **fields, size_t num_fields) {
    for (size_t i = 0; i < num_fields; i++) {
        free(fields[i]);
    }
    free(fields);
}

static long parse_integer(const char *str) {
    if (str == NULL || *str == '\0') return 0; // Invalid

    char *end;
    errno = 0;
    long val = strtol(str, &end, 10);

    if (errno == ERANGE || *end != '\0') {
        return 0; // Invalid
    }

    return val;
}

int main(void) {
    // Read first line: G V
    char *first_line = NULL;
    size_t len = 0;
    ssize_t read = getline(&first_line, &len, stdin);
    if (read == -1) {
        if (first_line) free(first_line);
        printf("ERR\n");
        return 0;
    }

    // Remove trailing newline if present
    if (read > 0 && first_line[read - 1] == '\n') {
        first_line[read - 1] = '\0';
    }

    // Parse G and V names
    char *space = strchr(first_line, ' ');
    if (!space) {
        free(first_line);
        printf("ERR\n");
        return 0;
    }
    *space = '\0';
    const char *G_name = first_line;
    const char *V_name = space + 1;

    // Read header line
    char *header_line = NULL;
    len = 0;
    read = getline(&header_line, &len, stdin);
    if (read == -1) {
        free(first_line);
        if (header_line) free(header_line);
        printf("ERR\n");
        return 0;
    }

    // Remove trailing newline
    if (read > 0 && header_line[read - 1] == '\n') {
        header_line[read - 1] = '\0';
    }

    // Parse header
    char **header_fields = NULL;
    size_t num_header_fields = 0;
    if (!parse_csv_line(header_line, &header_fields, &num_header_fields)) {
        free(first_line);
        free(header_line);
        printf("ERR\n");
        return 0;
    }

    // Find G and V indices
    int G_index = -1;
    int V_index = -1;
    for (size_t i = 0; i < num_header_fields; i++) {
        if (strcmp(header_fields[i], G_name) == 0) {
            G_index = (int)i;
        }
        if (strcmp(header_fields[i], V_name) == 0) {
            V_index = (int)i;
        }
    }

    if (G_index == -1 || V_index == -1) {
        free_fields(header_fields, num_header_fields);
        free(first_line);
        free(header_line);
        printf("ERR\n");
        return 0;
    }

    // Validate header has distinct names
    for (size_t i = 0; i < num_header_fields; i++) {
        for (size_t j = i + 1; j < num_header_fields; j++) {
            if (strcmp(header_fields[i], header_fields[j]) == 0) {
                free_fields(header_fields, num_header_fields);
                free(first_line);
                free(header_line);
                printf("ERR\n");
                return 0;
            }
        }
    }

    free(header_line);

    // Process data records
    GroupSum *groups = NULL;
    size_t num_groups = 0;
    size_t groups_capacity = 0;

    char *line = NULL;
    len = 0;
    while ((read = getline(&line, &len, stdin)) != -1) {
        // Remove trailing newline if present
        if (read > 0 && line[read - 1] == '\n') {
            line[read - 1] = '\0';
        }

        // Skip empty lines (single empty field)
        if (line[0] == '\0') {
            continue;
        }

        // Parse CSV line
        char **fields = NULL;
        size_t num_fields = 0;
        if (!parse_csv_line(line, &fields, &num_fields)) {
            free(line);
            free_fields(header_fields, num_header_fields);
            free(first_line);
            free(groups);
            printf("ERR\n");
            return 0;
        }

        // Validate number of fields matches header
        if (num_fields != num_header_fields) {
            free_fields(fields, num_fields);
            free(line);
            free_fields(header_fields, num_header_fields);
            free(first_line);
            free(groups);
            printf("ERR\n");
            return 0;
        }

        // Get group value
        const char *group_val = fields[G_index];
        long value = parse_integer(fields[V_index]);

        // Find or create group
        bool found = false;
        for (size_t i = 0; i < num_groups; i++) {
            if (strcmp(groups[i].key, group_val) == 0) {
                groups[i].value += value;
                found = true;
                break;
            }
        }

        if (!found) {
            if (num_groups >= groups_capacity) {
                size_t new_capacity = groups_capacity == 0 ? 8 : groups_capacity * 2;
                GroupSum *new_groups = realloc(groups, new_capacity * sizeof(GroupSum));
                if (!new_groups) {
                    free_fields(fields, num_fields);
                    free(line);
                    free_fields(header_fields, num_header_fields);
                    free(first_line);
                    free(groups);
                    printf("ERR\n");
                    return 0;
                }
                groups = new_groups;
                groups_capacity = new_capacity;
            }

            // Copy group value
            char *key_copy = strdup(group_val);
            if (!key_copy) {
                free_fields(fields, num_fields);
                free(line);
                free_fields(header_fields, num_header_fields);
                free(first_line);
                free(groups);
                printf("ERR\n");
                return 0;
            }

            groups[num_groups].key = key_copy;
            groups[num_groups].value = value;
            num_groups++;
        }

        free_fields(fields, num_fields);
    }

    free(line);
    free(first_line);
    free_fields(header_fields, num_header_fields);

    // Sort groups by key
    if (num_groups > 0) {
        qsort(groups, num_groups, sizeof(GroupSum), compare_strings);
    }

    // Output results
    for (size_t i = 0; i < num_groups; i++) {
        printf("%s\t%ld\n", groups[i].key, groups[i].value);
        free(groups[i].key);
    }
    free(groups);

    return 0;
}
