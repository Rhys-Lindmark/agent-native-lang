#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <math.h>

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

typedef struct JsonNode {
    JsonType type;
    struct JsonNode *next;
    union {
        struct {
            char *key;
            struct JsonNode *value;
        } object_member;
        struct JsonNode *array_element;
        char *string_value;
        char *number_text;
    } data;
} JsonNode;

typedef struct {
    JsonNode *root;
} JsonDocument;

typedef struct {
    const char *pos;
    const char *end;
    int line;
    int col;
} JsonParserState;

static void json_parser_init(JsonParserState *state, const char *input, size_t len) {
    state->pos = input;
    state->end = input + len;
    state->line = 1;
    state->col = 1;
}

static void json_error(JsonParserState *state, const char *msg) {
    (void)msg; // Unused in this implementation
    printf("ERR\n");
    exit(0);
}

static void skip_whitespace(JsonParserState *state) {
    while (state->pos < state->end) {
        char c = *state->pos;
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') {
            if (c == '\n') {
                state->line++;
                state->col = 1;
            } else if (c == '\r') {
                if (state->pos + 1 < state->end && state->pos[1] == '\n') {
                    state->pos++;
                }
                state->line++;
                state->col = 1;
            } else {
                state->col++;
            }
            state->pos++;
        } else {
            break;
        }
    }
}

static bool match(JsonParserState *state, const char *str) {
    size_t len = strlen(str);
    if (state->pos + len > state->end) {
        return false;
    }
    if (strncmp(state->pos, str, len) == 0) {
        state->pos += len;
        state->col += len;
        return true;
    }
    return false;
}

static JsonNode *parse_value(JsonParserState *state);
static JsonNode *parse_object(JsonParserState *state);
static JsonNode *parse_array(JsonParserState *state);
static JsonNode *parse_string(JsonParserState *state);
static JsonNode *parse_number(JsonParserState *state);

static JsonNode *parse_value(JsonParserState *state) {
    skip_whitespace(state);
    if (state->pos >= state->end) {
        json_error(state, "Unexpected end of input");
    }

    char c = *state->pos;
    if (c == '{') {
        return parse_object(state);
    } else if (c == '[') {
        return parse_array(state);
    } else if (c == '"') {
        return parse_string(state);
    } else if (c == '-' || isdigit(c)) {
        return parse_number(state);
    } else if (match(state, "true")) {
        JsonNode *node = malloc(sizeof(JsonNode));
        node->type = JSON_TRUE;
        return node;
    } else if (match(state, "false")) {
        JsonNode *node = malloc(sizeof(JsonNode));
        node->type = JSON_FALSE;
        return node;
    } else if (match(state, "null")) {
        JsonNode *node = malloc(sizeof(JsonNode));
        node->type = JSON_NULL;
        return node;
    }
    json_error(state, "Expected value");
    return NULL;
}

static JsonNode *parse_object(JsonParserState *state) {
    if (!match(state, "{")) {
        json_error(state, "Expected '{'");
    }

    JsonNode *obj = malloc(sizeof(JsonNode));
    obj->type = JSON_OBJECT;
    obj->next = NULL;

    skip_whitespace(state);
    if (match(state, "}")) {
        return obj;
    }

    JsonNode *members = NULL;
    JsonNode **tail = &members;

    while (1) {
        skip_whitespace(state);
        if (!match(state, "\"")) {
            json_error(state, "Expected '\"'");
        }

        JsonNode *member = malloc(sizeof(JsonNode));
        member->type = JSON_OBJECT;
        member->data.object_member.key = NULL;
        member->data.object_member.value = NULL;

        char *key_start = (char *)state->pos;
        while (state->pos < state->end && *state->pos != '"') {
            if (*state->pos == '\\') {
                state->pos++;
            }
            state->pos++;
        }
        if (state->pos >= state->end || !match(state, "\"")) {
            json_error(state, "Unterminated string");
        }

        size_t key_len = state->pos - key_start - 1;
        member->data.object_member.key = malloc(key_len + 1);
        memcpy(member->data.object_member.key, key_start, key_len);
        member->data.object_member.key[key_len] = '\0';

        skip_whitespace(state);
        if (!match(state, ":")) {
            json_error(state, "Expected ':'");
        }

        member->data.object_member.value = parse_value(state);

        *tail = member;
        tail = &member->next;

        skip_whitespace(state);
        if (match(state, "}")) {
            break;
        }
        if (!match(state, ",")) {
            json_error(state, "Expected ',' or '}'");
        }
    }

    obj->next = members;
    return obj;
}

static JsonNode *parse_array(JsonParserState *state) {
    if (!match(state, "[")) {
        json_error(state, "Expected '['");
    }

    JsonNode *arr = malloc(sizeof(JsonNode));
    arr->type = JSON_ARRAY;
    arr->next = NULL;

    skip_whitespace(state);
    if (match(state, "]")) {
        return arr;
    }

    JsonNode *elements = NULL;
    JsonNode **tail = &elements;

    while (1) {
        JsonNode *elem = parse_value(state);
        *tail = elem;
        tail = &elem->next;

        skip_whitespace(state);
        if (match(state, "]")) {
            break;
        }
        if (!match(state, ",")) {
            json_error(state, "Expected ',' or ']'");
        }
    }

    arr->next = elements;
    return arr;
}

static void parse_hex(JsonParserState *state, unsigned int *result) {
    *result = 0;
    for (int i = 0; i < 4; i++) {
        if (state->pos >= state->end) {
            json_error(state, "Invalid hex escape");
        }
        char c = *state->pos++;
        *result <<= 4;
        if (c >= '0' && c <= '9') {
            *result |= c - '0';
        } else if (c >= 'a' && c <= 'f') {
            *result |= c - 'a' + 10;
        } else if (c >= 'A' && c <= 'F') {
            *result |= c - 'A' + 10;
        } else {
            json_error(state, "Invalid hex escape");
        }
    }
}

static JsonNode *parse_string(JsonParserState *state) {
    if (!match(state, "\"")) {
        json_error(state, "Expected '\"'");
    }

    JsonNode *str = malloc(sizeof(JsonNode));
    str->type = JSON_STRING;
    str->data.string_value = NULL;

    char *buf = NULL;
    size_t len = 0;
    size_t cap = 0;

    while (state->pos < state->end) {
        char c = *state->pos;
        if (c == '"') {
            state->pos++;
            break;
        }

        if (c == '\\') {
            state->pos++;
            if (state->pos >= state->end) {
                json_error(state, "Unterminated string");
            }

            c = *state->pos++;
            switch (c) {
                case '"': case '\\': case '/': case 'b': case 'f': case 'n': case 'r': case 't':
                    if (len + 1 > cap) {
                        cap = cap ? cap * 2 : 16;
                        buf = realloc(buf, cap);
                    }
                    switch (c) {
                        case 'b': buf[len++] = '\b'; break;
                        case 'f': buf[len++] = '\f'; break;
                        case 'n': buf[len++] = '\n'; break;
                        case 'r': buf[len++] = '\r'; break;
                        case 't': buf[len++] = '\t'; break;
                        default: buf[len++] = c;
                    }
                    break;
                case 'u': {
                    unsigned int codepoint;
                    parse_hex(state, &codepoint);

                    if (codepoint >= 0xD800 && codepoint <= 0xDBFF) {
                        // High surrogate
                        if (state->pos + 5 > state->end || state->pos[0] != '\\' || state->pos[1] != 'u') {
                            json_error(state, "Invalid surrogate pair");
                        }
                        state->pos += 2;
                        unsigned int low;
                        parse_hex(state, &low);
                        if (low < 0xDC00 || low > 0xDFFF) {
                            json_error(state, "Invalid surrogate pair");
                        }
                        codepoint = 0x10000 + ((codepoint - 0xD800) << 10) + (low - 0xDC00);
                    } else if (codepoint >= 0xDC00 && codepoint <= 0xDFFF) {
                        // Low surrogate without high
                        json_error(state, "Invalid surrogate pair");
                    }

                    if (codepoint <= 0x7F) {
                        if (len + 1 > cap) {
                            cap = cap ? cap * 2 : 16;
                            buf = realloc(buf, cap);
                        }
                        buf[len++] = (char)codepoint;
                    } else if (codepoint <= 0x7FF) {
                        if (len + 2 > cap) {
                            cap = cap ? cap * 2 : 16;
                            buf = realloc(buf, cap);
                        }
                        buf[len++] = (char)(0xC0 | (codepoint >> 6));
                        buf[len++] = (char)(0x80 | (codepoint & 0x3F));
                    } else if (codepoint <= 0xFFFF) {
                        if (len + 3 > cap) {
                            cap = cap ? cap * 2 : 16;
                            buf = realloc(buf, cap);
                        }
                        buf[len++] = (char)(0xE0 | (codepoint >> 12));
                        buf[len++] = (char)(0x80 | ((codepoint >> 6) & 0x3F));
                        buf[len++] = (char)(0x80 | (codepoint & 0x3F));
                    } else {
                        if (len + 4 > cap) {
                            cap = cap ? cap * 2 : 16;
                            buf = realloc(buf, cap);
                        }
                        buf[len++] = (char)(0xF0 | (codepoint >> 18));
                        buf[len++] = (char)(0x80 | ((codepoint >> 12) & 0x3F));
                        buf[len++] = (char)(0x80 | ((codepoint >> 6) & 0x3F));
                        buf[len++] = (char)(0x80 | (codepoint & 0x3F));
                    }
                    break;
                }
                default:
                    json_error(state, "Invalid escape");
            }
        } else {
            if (c < 0x20) {
                json_error(state, "Control character in string");
            }
            if (len + 1 > cap) {
                cap = cap ? cap * 2 : 16;
                buf = realloc(buf, cap);
            }
            buf[len++] = c;
            state->pos++;
        }
    }

    if (state->pos > state->end || !match(state, "\"")) {
        json_error(state, "Unterminated string");
    }

    if (len == 0) {
        str->data.string_value = strdup("");
    } else {
        buf[len] = '\0';
        str->data.string_value = buf;
    }
    return str;
}

static JsonNode *parse_number(JsonParserState *state) {
    const char *start = state->pos;
    if (*state->pos == '-') {
        state->pos++;
    }

    if (state->pos >= state->end || !isdigit(*state->pos)) {
        json_error(state, "Invalid number");
    }

    if (*state->pos == '0') {
        state->pos++;
        if (state->pos < state->end && isdigit(*state->pos)) {
            json_error(state, "Leading zero in number");
        }
    } else {
        while (state->pos < state->end && isdigit(*state->pos)) {
            state->pos++;
        }
    }

    if (state->pos < state->end && *state->pos == '.') {
        state->pos++;
        if (state->pos >= state->end || !isdigit(*state->pos)) {
            json_error(state, "Invalid number");
        }
        while (state->pos < state->end && isdigit(*state->pos)) {
            state->pos++;
        }
    }

    if (state->pos < state->end && (*state->pos == 'e' || *state->pos == 'E')) {
        state->pos++;
        if (state->pos < state->end && (*state->pos == '+' || *state->pos == '-')) {
            state->pos++;
        }
        if (state->pos >= state->end || !isdigit(*state->pos)) {
            json_error(state, "Invalid number");
        }
        while (state->pos < state->end && isdigit(*state->pos)) {
            state->pos++;
        }
    }

    size_t len = state->pos - start;
    JsonNode *num = malloc(sizeof(JsonNode));
    num->type = JSON_NUMBER;
    num->data.number_text = malloc(len + 1);
    memcpy(num->data.number_text, start, len);
    num->data.number_text[len] = '\0';
    return num;
}

static void free_json_node(JsonNode *node) {
    if (!node) return;
    switch (node->type) {
        case JSON_OBJECT: {
            JsonNode *member = node->next;
            while (member) {
                JsonNode *next = member->next;
                free(member->data.object_member.key);
                free_json_node(member->data.object_member.value);
                free(member);
                member = next;
            }
            break;
        }
        case JSON_ARRAY: {
            JsonNode *elem = node->next;
            while (elem) {
                JsonNode *next = elem->next;
                free_json_node(elem);
                elem = next;
            }
            break;
        }
        case JSON_STRING:
            free(node->data.string_value);
            break;
        case JSON_NUMBER:
            free(node->data.number_text);
            break;
        default:
            break;
    }
    free(node);
}

static int compare_keys(const void *a, const void *b) {
    const JsonNode *node_a = *(const JsonNode **)a;
    const JsonNode *node_b = *(const JsonNode **)b;
    return strcmp(node_a->data.object_member.key, node_b->data.object_member.key);
}

static void print_json(JsonNode *node, int depth);

static void print_string(const char *str) {
    putchar('"');
    while (*str) {
        switch (*str) {
            case '"': printf("\\\""); break;
            case '\\': printf("\\\\"); break;
            case '\n': printf("\\n"); break;
            case '\t': printf("\\t"); break;
            case '\r': printf("\\r"); break;
            default:
                if ((unsigned char)*str < 0x20) {
                    printf("\\u%04x", (unsigned char)*str);
                } else {
                    putchar(*str);
                }
                break;
        }
        str++;
    }
    putchar('"');
}

static void print_value(JsonNode *node, int depth) {
    switch (node->type) {
        case JSON_OBJECT: {
            putchar('{');
            if (node->next) {
                putchar('\n');
                JsonNode *members[node->next ? 1 : 0];
                size_t count = 0;
                JsonNode *member = node->next;
                while (member) {
                    members[count++] = member;
                    member = member->next;
                }
                qsort(members, count, sizeof(JsonNode *), compare_keys);
                for (size_t i = 0; i < count; i++) {
                    for (int d = 0; d < depth + 1; d++) putchar(' ');
                    print_string(members[i]->data.object_member.key);
                    printf(": ");
                    print_json(members[i]->data.object_member.value, depth + 1);
                    if (i < count - 1) printf(",\n");
                    else putchar('\n');
                }
                for (int d = 0; d < depth; d++) putchar(' ');
            }
            putchar('}');
            break;
        }
        case JSON_ARRAY: {
            putchar('[');
            if (node->next) {
                putchar('\n');
                JsonNode *elem = node->next;
                int index = 0;
                while (elem) {
                    for (int d = 0; d < depth + 1; d++) putchar(' ');
                    print_json(elem, depth + 1);
                    if (elem->next) printf(",\n");
                    else putchar('\n');
                    elem = elem->next;
                    index++;
                }
                for (int d = 0; d < depth; d++) putchar(' ');
            }
            putchar(']');
            break;
        }
        case JSON_STRING:
            print_string(node->data.string_value);
            break;
        case JSON_NUMBER:
            printf("%s", node->data.number_text);
            break;
        case JSON_TRUE:
            printf("true");
            break;
        case JSON_FALSE:
            printf("false");
            break;
        case JSON_NULL:
            printf("null");
            break;
    }
}

static void print_json(JsonNode *node, int depth) {
    print_value(node, depth);
}

int main() {
    // Read entire stdin
    size_t len = 0;
    size_t cap = 4096;
    char *buf = malloc(cap);
    size_t pos = 0;

    while (1) {
        if (pos + 4096 > cap) {
            cap *= 2;
            buf = realloc(buf, cap);
        }
        size_t n = fread(buf + pos, 1, cap - pos - 1, stdin);
        if (n == 0) break;
        pos += n;
    }

    if (ferror(stdin)) {
        printf("ERR\n");
        free(buf);
        return 0;
    }

    buf[pos] = '\0';

    JsonParserState state;
    json_parser_init(&state, buf, pos);

    JsonNode *root = parse_value(&state);
    skip_whitespace(&state);

    if (state.pos != state.end) {
        json_error(&state, "Trailing garbage");
    }

    print_json(root, 0);
    putchar('\n');

    free_json_node(root);
    free(buf);
    return 0;
}
