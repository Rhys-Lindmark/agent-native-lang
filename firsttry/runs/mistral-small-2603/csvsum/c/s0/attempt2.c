#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_FIELDS 1024
#define MAX_GROUP 1024
#define MAX_LINE 1048576

typedef struct {
    char *name;
    int index;
} HeaderField;

typedef struct {
    HeaderField *fields;
    int count;
} Header;

typedef struct {
    char **values;
} Record;

typedef struct {
    char *group;
    long long sum;
} GroupSum;

GroupSum *group_sums = NULL;
int group_sums_count = 0;
int group_sums_capacity = 0;

void free_header(Header *h) {
    for (int i = 0; i < h->count; i++) {
        free(h->fields[i].name);
    }
    free(h->fields);
}

int parse_header(const char *line, Header *h, int *group_index, int *value_index) {
    char *copy = strdup(line);
    if (!copy) return 0;

    char *token = strtok(copy, ",");
    h->count = 0;
    *group_index = -1;
    *value_index = -1;

    while (token) {
        // Trim whitespace
        while (isspace((unsigned char)*token)) token++;

        char *end = token + strlen(token) - 1;
        while (end >= token && isspace((unsigned char)*end)) end--;
        *(end + 1) = '\0';

        if (strlen(token) == 0) {
            free(copy);
            return 0; // Empty field in header
        }

        HeaderField *field = &h->fields[h->count];
        field->name = strdup(token);
        if (!field->name) {
            free(copy);
            return 0;
        }

        // Compare with the first line's group and value names
        if (strcmp(token, "city") == 0) {
            *group_index = h->count;
        } else if (strcmp(token, "amount") == 0) {
            *value_index = h->count;
        }

        h->count++;
        token = strtok(NULL, ",");
    }

    free(copy);

    if (*group_index == -1 || *value_index == -1) {
        return 0;
    }

    return 1;
}

int is_quoted(const char *field) {
    return field[0] == '"' && field[strlen(field)-1] == '"';
}

char *parse_field(const char *field) {
    if (is_quoted(field)) {
        size_t len = strlen(field);
        char *result = malloc(len - 1);
        if (!result) return NULL;

        size_t j = 0;
        for (size_t i = 1; i < len - 1; i++) {
            if (field[i] == '"' && field[i+1] == '"') {
                result[j++] = '"';
                i++;
            } else {
                result[j++] = field[i];
            }
        }
        result[j] = '\0';
        return result;
    } else {
        return strdup(field);
    }
}

int parse_record(const char *line, const Header *header, Record *record) {
    record->values = malloc(header->count * sizeof(char *));
    if (!record->values) return 0;

    char *copy = strdup(line);
    if (!copy) {
        free(record->values);
        return 0;
    }

    int field_count = 0;
    char *token = copy;
    int in_quotes = 0;
    char *field_start = copy;
    char *p = copy;

    while (*p) {
        if (in_quotes) {
            if (*p == '"') {
                if (*(p+1) == '"') {
                    p += 2;
                } else {
                    in_quotes = 0;
                    p++;
                }
            } else {
                p++;
            }
        } else {
            if (*p == '"') {
                in_quotes = 1;
                field_start = p;
                p++;
            } else if (*p == ',') {
                *p = '\0';
                char *field = parse_field(field_start);
                if (!field) {
                    free(copy);
                    for (int i = 0; i < field_count; i++) free(record->values[i]);
                    free(record->values);
                    return 0;
                }
                record->values[field_count++] = field;
                field_start = p + 1;
                p++;
            } else {
                p++;
            }
        }
    }

    // Handle last field
    char *field = parse_field(field_start);
    if (!field) {
        free(copy);
        for (int i = 0; i < field_count; i++) free(record->values[i]);
        free(record->values);
        return 0;
    }
    record->values[field_count++] = field;

    if (field_count != header->count) {
        free(copy);
        for (int i = 0; i < field_count; i++) free(record->values[i]);
        free(record->values);
        return 0;
    }

    free(copy);
    return 1;
}

int is_integer(const char *s) {
    if (*s == '\0') return 0;

    int start = 0;
    if (*s == '-') {
        start = 1;
        if (s[1] == '\0') return 0;
    }

    for (int i = start; s[i]; i++) {
        if (!isdigit((unsigned char)s[i])) return 0;
    }

    return 1;
}

int add_to_group(const Record *record, int group_index, int value_index) {
    const char *group = record->values[group_index];
    const char *value_str = record->values[value_index];

    if (!is_integer(value_str)) {
        return 0;
    }

    long long value = atoll(value_str);

    // Find existing group
    for (int i = 0; i < group_sums_count; i++) {
        if (strcmp(group_sums[i].group, group) == 0) {
            group_sums[i].sum += value;
            return 1;
        }
    }

    // Add new group
    if (group_sums_count >= group_sums_capacity) {
        int new_capacity = group_sums_capacity == 0 ? 16 : group_sums_capacity * 2;
        GroupSum *new_sums = realloc(group_sums, new_capacity * sizeof(GroupSum));
        if (!new_sums) return 0;

        group_sums = new_sums;
        group_sums_capacity = new_capacity;
    }

    group_sums[group_sums_count].group = strdup(group);
    if (!group_sums[group_sums_count].group) return 0;

    group_sums[group_sums_count].sum = value;
    group_sums_count++;

    return 1;
}

int cmp_group_sums(const void *a, const void *b) {
    const GroupSum *ga = (const GroupSum *)a;
    const GroupSum *gb = (const GroupSum *)b;
    return strcmp(ga->group, gb->group);
}

void process_input() {
    char line[MAX_LINE];
    if (!fgets(line, sizeof(line), stdin)) {
        return; // Empty input
    }

    // Parse header
    Header header;
    header.fields = malloc(MAX_FIELDS * sizeof(HeaderField));
    if (!header.fields) {
        printf("ERR\n");
        return;
    }

    int group_index, value_index;
    if (!parse_header(line, &header, &group_index, &value_index)) {
        free(header.fields);
        printf("ERR\n");
        return;
    }

    // Process data records
    while (fgets(line, sizeof(line), stdin)) {
        // Skip empty line
        if (line[0] == '\n') {
            continue;
        }

        // Remove trailing newline if present
        size_t len = strlen(line);
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
        }

        // Skip empty line after removing newline
        if (line[0] == '\0') {
            continue;
        }

        Record record;
        if (!parse_record(line, &header, &record)) {
            free_header(&header);
            printf("ERR\n");
            return;
        }

        if (!add_to_group(&record, group_index, value_index)) {
            free_header(&header);
            for (int i = 0; i < header.count; i++) {
                free(record.values[i]);
            }
            free(record.values);
            printf("ERR\n");
            return;
        }

        for (int i = 0; i < header.count; i++) {
            free(record.values[i]);
        }
        free(record.values);
    }

    free_header(&header);

    // Sort and print results
    qsort(group_sums, group_sums_count, sizeof(GroupSum), cmp_group_sums);

    for (int i = 0; i < group_sums_count; i++) {
        printf("%s\t%lld\n", group_sums[i].group, group_sums[i].sum);
        free(group_sums[i].group);
    }

    free(group_sums);
    group_sums = NULL;
    group_sums_count = 0;
    group_sums_capacity = 0;
}

int main() {
    process_input();
    return 0;
}
