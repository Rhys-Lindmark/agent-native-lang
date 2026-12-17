#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>

typedef enum {
    JSON_VALUE,
    JSON_OBJECT,
    JSON_ARRAY,
    JSON_STRING,
    JSON_NUMBER,
    JSON_TRUE,
    JSON_FALSE,
    JSON_NULL
} JsonType;

typedef struct JsonValue JsonValue;

struct JsonValue {
    JsonType type;
    union {
        struct {
            JsonValue *members;
            size_t count;
            size_t capacity;
        } object;
        struct {
            JsonValue *elements;
            size_t count;
            size_t capacity;
        } array;
        struct {
            char *str;
            size_t len;
        } string;
        double number;
        char *raw_number;
    } value;
};

static JsonValue *json_parse_value(const char **input);
static void json_free_value(JsonValue *value);
static int json_sort_compare(const void *a, const void *b);
static void json_print_canonical(const JsonValue *value, int indent);
static char *json_decode_string(const char *input, size_t *len);
static char *json_encode_string(const char *input, size_t len);
static void json_print_string(const char *input, size_t len);
static void json_print_indent(int indent);

static void json_print_indent(int indent) {
    for (int i = 0; i < indent; i++) {
        putchar(' ');
    }
}

static char *json_decode_string(const char *input, size_t *len) {
    size_t capacity = 32;
    size_t length = 0;
    char *output = malloc(capacity);
    if (!output) return NULL;

    while (*input) {
        if (*input == '"') {
            input++;
            break;
        }

        if (*input == '\\') {
            input++;
            switch (*input) {
                case '"': output[length++] = '"'; break;
                case '\\': output[length++] = '\\'; break;
                case '/': output[length++] = '/'; break;
                case 'b': output[length++] = '\b'; break;
                case 'f': output[length++] = '\f'; break;
                case 'n': output[length++] = '\n'; break;
                case 'r': output[length++] = '\r'; break;
                case 't': output[length++] = '\t'; break;
                case 'u': {
                    unsigned int codepoint = 0;
                    for (int i = 0; i < 4; i++) {
                        input++;
                        if (!isxdigit(*input)) {
                            free(output);
                            return NULL;
                        }
                        codepoint = (codepoint << 4) | (isdigit(*input) ? (*input - '0') : (tolower(*input) - 'a' + 10));
                    }

                    // Handle surrogate pairs
                    if (codepoint >= 0xD800 && codepoint <= 0xDBFF) {
                        if (input[1] != '\\' || input[2] != 'u') {
                            free(output);
                            return NULL;
                        }
                        unsigned int low = 0;
                        input += 3;
                        for (int i = 0; i < 4; i++) {
                            if (!isxdigit(*input)) {
                                free(output);
                                return NULL;
                            }
                            low = (low << 4) | (isdigit(*input) ? (*input - '0') : (tolower(*input) - 'a' + 10));
                            input++;
                        }
                        if (low < 0xDC00 || low > 0xDFFF) {
                            free(output);
                            return NULL;
                        }
                        codepoint = 0x10000 + ((codepoint - 0xD800) << 10) + (low - 0xDC00);
                    } else if (codepoint >= 0xDC00 && codepoint <= 0xDFFF) {
                        // Unpaired low surrogate
                        free(output);
                        return NULL;
                    }

                    // Encode as UTF-8
                    if (codepoint <= 0x7F) {
                        if (length + 1 >= capacity) {
                            capacity *= 2;
                            char *new_output = realloc(output, capacity);
                            if (!new_output) {
                                free(output);
                                return NULL;
                            }
                            output = new_output;
                        }
                        output[length++] = (char)codepoint;
                    } else if (codepoint <= 0x7FF) {
                        if (length + 2 >= capacity) {
                            capacity *= 2;
                            char *new_output = realloc(output, capacity);
                            if (!new_output) {
                                free(output);
                                return NULL;
                            }
                            output = new_output;
                        }
                        output[length++] = (char)(0xC0 | (codepoint >> 6));
                        output[length++] = (char)(0x80 | (codepoint & 0x3F));
                    } else if (codepoint <= 0xFFFF) {
                        if (length + 3 >= capacity) {
                            capacity *= 2;
                            char *new_output = realloc(output, capacity);
                            if (!new_output) {
                                free(output);
                                return NULL;
                            }
                            output = new_output;
                        }
                        output[length++] = (char)(0xE0 | (codepoint >> 12));
                        output[length++] = (char)(0x80 | ((codepoint >> 6) & 0x3F));
                        output[length++] = (char)(0x80 | (codepoint & 0x3F));
                    } else {
                        if (length + 4 >= capacity) {
                            capacity *= 2;
                            char *new_output = realloc(output, capacity);
                            if (!new_output) {
                                free(output);
                                return NULL;
                            }
                            output = new_output;
                        }
                        output[length++] = (char)(0xF0 | (codepoint >> 18));
                        output[length++] = (char)(0x80 | ((codepoint >> 12) & 0x3F));
                        output[length++] = (char)(0x80 | ((codepoint >> 6) & 0x3F));
                        output[length++] = (char)(0x80 | (codepoint & 0x3F));
                    }
                    break;
                }
                default: {
                    free(output);
                    return NULL;
                }
            }
        } else {
            // Check for control characters
            if ((unsigned char)*input < 0x20) {
                free(output);
                return NULL;
            }
            if (length + 1 >= capacity) {
                capacity *= 2;
                char *new_output = realloc(output, capacity);
                if (!new_output) {
                    free(output);
                    return NULL;
                }
                output = new_output;
            }
            output[length++] = *input++;
        }
    }

    *len = length;
    output[length] = '\0';
    return output;
}

static char *json_encode_string(const char *input, size_t len) {
    size_t capacity = len * 2 + 3; // Worst case: all chars need escaping
    char *output = malloc(capacity);
    if (!output) return NULL;

    size_t j = 0;
    output[j++] = '"';

    for (size_t i = 0; i < len; i++) {
        unsigned char c = input[i];
        switch (c) {
            case '"': output[j++] = '\\'; output[j++] = '"'; break;
            case '\\': output[j++] = '\\'; output[j++] = '\\'; break;
            case '\n': output[j++] = '\\'; output[j++] = 'n'; break;
            case '\t': output[j++] = '\\'; output[j++] = 't'; break;
            case '\r': output[j++] = '\\'; output[j++] = 'r'; break;
            default:
                if (c < 0x20) {
                    // Encode as \uXXXX
                    snprintf(output + j, capacity - j, "\\u%04x", c);
                    j += 6;
                } else {
                    output[j++] = c;
                }
                break;
        }
    }

    output[j++] = '"';
    output[j] = '\0';
    return output;
}

static void json_print_string(const char *input, size_t len) {
    for (size_t i = 0; i < len; i++) {
        unsigned char c = input[i];
        switch (c) {
            case '"': printf("\\\""); break;
            case '\\': printf("\\\\"); break;
            case '\n': printf("\\n"); break;
            case '\t': printf("\\t"); break;
            case '\r': printf("\\r"); break;
            default:
                if (c < 0x20) {
                    printf("\\u%04x", c);
                } else {
                    putchar(c);
                }
                break;
        }
    }
}

static JsonValue *json_parse_value(const char **input) {
    while (isspace((unsigned char)**input)) {
        (*input)++;
    }

    if (**input == '{') {
        (*input)++;
        JsonValue *value = malloc(sizeof(JsonValue));
        if (!value) return NULL;
        value->type = JSON_OBJECT;
        value->value.object.members = NULL;
        value->value.object.count = 0;
        value->value.object.capacity = 0;

        while (1) {
            while (isspace((unsigned char)**input)) {
                (*input)++;
            }

            if (**input == '}') {
                (*input)++;
                return value;
            }

            // Parse key
            if (**input != '"') {
                json_free_value(value);
                return NULL;
            }
            (*input)++;

            size_t key_len;
            char *key = json_decode_string(*input, &key_len);
            if (!key) {
                json_free_value(value);
                return NULL;
            }

            while (*input - key - 1 < key_len) (*input)++;

            while (isspace((unsigned char)**input)) {
                (*input)++;
            }

            if (**input != ':') {
                free(key);
                json_free_value(value);
                return NULL;
            }
            (*input)++;

            // Parse value
            JsonValue *member_value = json_parse_value(input);
            if (!member_value) {
                free(key);
                json_free_value(value);
                return NULL;
            }

            // Add to object
            if (value->value.object.count >= value->value.object.capacity) {
                size_t new_capacity = value->value.object.capacity == 0 ? 4 : value->value.object.capacity * 2;
                JsonValue *new_members = realloc(value->value.object.members, new_capacity * sizeof(JsonValue));
                if (!new_members) {
                    free(key);
                    json_free_value(member_value);
                    json_free_value(value);
                    return NULL;
                }
                value->value.object.members = new_members;
                value->value.object.capacity = new_capacity;
            }

            // Create a member object
            JsonValue *member = &value->value.object.members[value->value.object.count];
            member->type = JSON_STRING;
            member->value.string.str = key;
            member->value.string.len = key_len;
            member->value.object.members = member_value;

            value->value.object.count++;

            // Check for comma or }
            while (isspace((unsigned char)**input)) {
                (*input)++;
            }

            if (**input == '}') {
                (*input)++;
                return value;
            } else if (**input == ',') {
                (*input)++;
            } else {
                json_free_value(value);
                return NULL;
            }
        }
    } else if (**input == '[') {
        (*input)++;
        JsonValue *value = malloc(sizeof(JsonValue));
        if (!value) return NULL;
        value->type = JSON_ARRAY;
        value->value.array.elements = NULL;
        value->value.array.count = 0;
        value->value.array.capacity = 0;

        while (1) {
            while (isspace((unsigned char)**input)) {
                (*input)++;
            }

            if (**input == ']') {
                (*input)++;
                return value;
            }

            JsonValue *element = json_parse_value(input);
            if (!element) {
                json_free_value(value);
                return NULL;
            }

            if (value->value.array.count >= value->value.array.capacity) {
                size_t new_capacity = value->value.array.capacity == 0 ? 4 : value->value.array.capacity * 2;
                JsonValue *new_elements = realloc(value->value.array.elements, new_capacity * sizeof(JsonValue));
                if (!new_elements) {
                    json_free_value(element);
                    json_free_value(value);
                    return NULL;
                }
                value->value.array.elements = new_elements;
                value->value.array.capacity = new_capacity;
            }

            value->value.array.elements[value->value.array.count++] = *element;
            free(element);

            while (isspace((unsigned char)**input)) {
                (*input)++;
            }

            if (**input == ']') {
                (*input)++;
                return value;
            } else if (**input == ',') {
                (*input)++;
            } else {
                json_free_value(value);
                return NULL;
            }
        }
    } else if (**input == '"') {
        (*input)++;
        size_t len;
        char *str = json_decode_string(*input, &len);
        if (!str) return NULL;

        while (*input - str - 1 < len) (*input)++;

        JsonValue *value = malloc(sizeof(JsonValue));
        if (!value) {
            free(str);
            return NULL;
        }
        value->type = JSON_STRING;
        value->value.string.str = str;
        value->value.string.len = len;
        return value;
    } else if (strncmp(*input, "true", 4) == 0) {
        *input += 4;
        JsonValue *value = malloc(sizeof(JsonValue));
        if (!value) return NULL;
        value->type = JSON_TRUE;
        return value;
    } else if (strncmp(*input, "false", 5) == 0) {
        *input += 5;
        JsonValue *value = malloc(sizeof(JsonValue));
        if (!value) return NULL;
        value->type = JSON_FALSE;
        return value;
    } else if (strncmp(*input, "null", 4) == 0) {
        *input += 4;
        JsonValue *value = malloc(sizeof(JsonValue));
        if (!value) return NULL;
        value->type = JSON_NULL;
        return value;
    } else {
        // Parse number
        const char *start = *input;
        bool has_digit = false;
        bool has_dot = false;
        bool has_exp = false;

        if (**input == '-') {
            (*input)++;
        }

        while (isdigit((unsigned char)**input)) {
            has_digit = true;
            (*input)++;
        }

        if (**input == '.') {
            has_dot = true;
            (*input)++;
            while (isdigit((unsigned char)**input)) {
                (*input)++;
            }
        }

        if (**input == 'e' || **input == 'E') {
            has_exp = true;
            (*input)++;
            if (**input == '+' || **input == '-') {
                (*input)++;
            }
            if (!isdigit((unsigned char)**input)) {
                return NULL;
            }
            while (isdigit((unsigned char)**input)) {
                (*input)++;
            }
        }

        if (!has_digit) {
            return NULL;
        }

        // Check for invalid number formats
        if ((*input)[-1] == '.' || (*input)[-1] == 'e' || (*input)[-1] == 'E') {
            return NULL;
        }

        size_t num_len = *input - start;
        char *num_str = malloc(num_len + 1);
        if (!num_str) return NULL;
        memcpy(num_str, start, num_len);
        num_str[num_len] = '\0';

        JsonValue *value = malloc(sizeof(JsonValue));
        if (!value) {
            free(num_str);
            return NULL;
        }
        value->type = JSON_NUMBER;
        value->value.raw_number = num_str;
        return value;
    }
}

static void json_free_value(JsonValue *value) {
    if (!value) return;

    switch (value->type) {
        case JSON_OBJECT:
            for (size_t i = 0; i < value->value.object.count; i++) {
                free(value->value.object.members[i].value.string.str);
                json_free_value(&value->value.object.members[i].value.object.members[i]);
            }
            free(value->value.object.members);
            break;
        case JSON_ARRAY:
            for (size_t i = 0; i < value->value.array.count; i++) {
                json_free_value(&value->value.array.elements[i]);
            }
            free(value->value.array.elements);
            break;
        case JSON_STRING:
            free(value->value.string.str);
            break;
        case JSON_NUMBER:
            free(value->value.raw_number);
            break;
        default:
            break;
    }
    free(value);
}

static int json_sort_compare(const void *a, const void *b) {
    const JsonValue *obj_a = a;
    const JsonValue *obj_b = b;

    const char *str_a = obj_a->value.string.str;
    const char *str_b = obj_b->value.string.str;

    size_t len_a = obj_a->value.string.len;
    size_t len_b = obj_b->value.string.len;

    size_t min_len = len_a < len_b ? len_a : len_b;

    for (size_t i = 0; i < min_len; i++) {
        uint16_t code_a = (unsigned char)str_a[i];
        uint16_t code_b = (unsigned char)str_b[i];

        if (code_a != code_b) {
            return code_a - code_b;
        }
    }

    return (int)len_a - (int)len_b;
}

static void json_print_canonical(const JsonValue *value, int indent) {
    switch (value->type) {
        case JSON_OBJECT: {
            if (value->value.object.count == 0) {
                json_print_indent(indent);
                printf("{}\n");
                return;
            }

            json_print_indent(indent);
            printf("{\n");

            // Sort members by key
            qsort(value->value.object.members, value->value.object.count, sizeof(JsonValue), json_sort_compare);

            for (size_t i = 0; i < value->value.object.count; i++) {
                json_print_indent(indent + 2);
                json_print_string(value->value.object.members[i].value.string.str,
                                 value->value.object.members[i].value.string.len);
                printf(": ");

                json_print_canonical(&value->value.object.members[i].value.object.members[i], indent + 2);

                if (i < value->value.object.count - 1) {
                    printf(",");
                }
                putchar('\n');
            }

            json_print_indent(indent);
            printf("}\n");
            break;
        }
        case JSON_ARRAY: {
            if (value->value.array.count == 0) {
                json_print_indent(indent);
                printf("[]\n");
                return;
            }

            json_print_indent(indent);
            printf("[\n");

            for (size_t i = 0; i < value->value.array.count; i++) {
                json_print_canonical(&value->value.array.elements[i], indent + 2);
                if (i < value->value.array.count - 1) {
                    printf(",");
                }
                putchar('\n');
            }

            json_print_indent(indent);
            printf("]\n");
            break;
        }
        case JSON_STRING: {
            json_print_string(value->value.string.str, value->value.string.len);
            break;
        }
        case JSON_NUMBER: {
            printf("%s", value->value.raw_number);
            break;
        }
        case JSON_TRUE: {
            printf("true");
            break;
        }
        case JSON_FALSE: {
            printf("false");
            break;
        }
        case JSON_NULL: {
            printf("null");
            break;
        }
    }
}

int main(void) {
    // Read entire stdin
    fseek(stdin, 0, SEEK_END);
    long size = ftell(stdin);
    if (size < 0) {
        printf("ERR\n");
        return 0;
    }
    fseek(stdin, 0, SEEK_SET);

    char *buffer = malloc(size + 1);
    if (!buffer) {
        printf("ERR\n");
        return 0;
    }

    if (fread(buffer, 1, size, stdin) != (size_t)size) {
        free(buffer);
        printf("ERR\n");
        return 0;
    }
    buffer[size] = '\0';

    // Parse the JSON
    const char *input = buffer;
    JsonValue *value = json_parse_value(&input);

    // Check for trailing garbage
    while (isspace((unsigned char)*input)) {
        input++;
    }

    if (value == NULL || *input != '\0') {
        printf("ERR\n");
        free(buffer);
        if (value) json_free_value(value);
        return 0;
    }

    // Print canonical form
    json_print_canonical(value, 0);

    // Clean up
    json_free_value(value);
    free(buffer);
    return 0;
}
