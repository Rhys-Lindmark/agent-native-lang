#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <math.h>
#include <stdint.h>

/* Forward declarations */
typedef struct JsonValue JsonValue;

typedef enum {
    JSON_NULL,
    JSON_TRUE,
    JSON_FALSE,
    JSON_NUMBER,
    JSON_STRING,
    JSON_ARRAY,
    JSON_OBJECT
} JsonType;

struct JsonValue {
    JsonType type;
    union {
        char *number_text;      /* For numbers: exact text from input */
        char *string_value;     /* For strings: decoded UTF-8 string (may contain surrogates as \uD800-\uDFFF encoded in UTF-8? No, we store code points) */
        struct {
            JsonValue **items;
            size_t count;
        } array;
        struct {
            char **keys;
            JsonValue **values;
            size_t count;
        } object;
    };
};

/* Global error flag */
static int parse_error = 0;

/* Helper: skip whitespace */
static void skip_ws(const char **p) {
    while (**p == ' ' || **p == '\t' || **p == '\r' || **p == '\n') {
        (*p)++;
    }
}

/* Helper: read a hex digit value */
static int hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* Parse a unicode escape sequence starting at p (after \u). Returns code point or -1 on error. Advances p past the 4 hex digits. */
static long parse_unicode_escape(const char **p) {
    const char *start = *p;
    long cp = 0;
    for (int i = 0; i < 4; i++) {
        int h = hex_val(**p);
        if (h < 0) {
            *p = start;
            return -1;
        }
        cp = (cp << 4) | h;
        (*p)++;
    }
    return cp;
}

/* Encode a code point to UTF-8 into buf. Returns number of bytes written. */
static int encode_utf8(uint32_t cp, char *buf) {
    if (cp <= 0x7F) {
        buf[0] = (char)cp;
        return 1;
    } else if (cp <= 0x7FF) {
        buf[0] = (char)(0xC0 | (cp >> 6));
        buf[1] = (char)(0x80 | (cp & 0x3F));
        return 2;
    } else if (cp <= 0xFFFF) {
        buf[0] = (char)(0xE0 | (cp >> 12));
        buf[1] = (char)(0x80 | ((cp >> 6) & 0x3F));
        buf[2] = (char)(0x80 | (cp & 0x3F));
        return 3;
    } else if (cp <= 0x10FFFF) {
        buf[0] = (char)(0xF0 | (cp >> 18));
        buf[1] = (char)(0x80 | ((cp >> 12) & 0x3F));
        buf[2] = (char)(0x80 | ((cp >> 6) & 0x3F));
        buf[3] = (char)(0x80 | (cp & 0x3F));
        return 4;
    }
    return 0;
}

/* Decode a single UTF-8 character from p, advancing p. Returns code point. */
static uint32_t decode_utf8_char(const char **p) {
    unsigned char c = (unsigned char)**p;
    if (c <= 0x7F) {
        (*p)++;
        return c;
    } else if ((c & 0xE0) == 0xC0) {
        if ((*p)[1] == '\0' || (((unsigned char)(*p)[1] & 0xC0) != 0x80)) {
            /* Invalid continuation byte */
            (*p)++;
            return 0xFFFD; /* Replacement char, but we'll handle errors elsewhere */
        }
        uint32_t cp = ((uint32_t)(c & 0x1F) << 6) | ((unsigned char)(*p)[1] & 0x3F);
        *p += 2;
        return cp;
    } else if ((c & 0xF0) == 0xE0) {
        if ((*p)[1] == '\0' || (*p)[2] == '\0' || 
            (((unsigned char)(*p)[1] & 0xC0) != 0x80) ||
            (((unsigned char)(*p)[2] & 0xC0) != 0x80)) {
            (*p)++;
            return 0xFFFD;
        }
        uint32_t cp = ((uint32_t)(c & 0x0F) << 12) | 
                      ((uint32_t)((unsigned char)(*p)[1] & 0x3F) << 6) |
                      ((unsigned char)(*p)[2] & 0x3F);
        *p += 3;
        return cp;
    } else if ((c & 0xF8) == 0xF0) {
        if ((*p)[1] == '\0' || (*p)[2] == '\0' || (*p)[3] == '\0' ||
            (((unsigned char)(*p)[1] & 0xC0) != 0x80) ||
            (((unsigned char)(*p)[2] & 0xC0) != 0x80) ||
            (((unsigned char)(*p)[3] & 0xC0) != 0x80)) {
            (*p)++;
            return 0xFFFD;
        }
        uint32_t cp = ((uint32_t)(c & 0x07) << 18) | 
                      ((uint32_t)((unsigned char)(*p)[1] & 0x3F) << 12) |
                      ((uint32_t)((unsigned char)(*p)[2] & 0x3F) << 6) |
                      ((unsigned char)(*p)[3] & 0x3F);
        *p += 4;
        return cp;
    }
    /* Invalid leading byte */
    (*p)++;
    return 0xFFFD;
}

/* Check if a UTF-8 string is valid. Also checks for overlong encodings and surrogates. */
static int is_valid_utf8_string(const char *s) {
    while (*s) {
        unsigned char c = (unsigned char)*s;
        if (c <= 0x7F) {
            s++;
        } else if ((c & 0xE0) == 0xC0) {
            if (c < 0xC2) return 0; /* Overlong */
            if (s[1] == '\0' || ((unsigned char)s[1] & 0xC0) != 0x80) return 0;
            s += 2;
        } else if ((c & 0xF0) == 0xE0) {
            if (s[1] == '\0' || s[2] == '\0') return 0;
            if (((unsigned char)s[1] & 0xC0) != 0x80 || ((unsigned char)s[2] & 0xC0) != 0x80) return 0;
            /* Check for overlong */
            if (c == 0xE0 && (unsigned char)s[1] < 0xA0) return 0;
            /* Check for surrogates U+D800-U+DFFF */
            if (c == 0xED && (unsigned char)s[1] >= 0xA0) return 0;
            s += 3;
        } else if ((c & 0xF8) == 0xF0) {
            if (s[1] == '\0' || s[2] == '\0' || s[3] == '\0') return 0;
            if (((unsigned char)s[1] & 0xC0) != 0x80 || ((unsigned char)s[2] & 0xC0) != 0x80 || ((unsigned char)s[3] & 0xC0) != 0x80) return 0;
            /* Check for overlong */
            if (c == 0xF0 && (unsigned char)s[1] < 0x90) return 0;
            /* Check max U+10FFFF */
            if (c == 0xF4 && (unsigned char)s[1] > 0x8F) return 0;
            if (c > 0xF4) return 0;
            s += 4;
        } else {
            return 0;
        }
    }
    return 1;
}

/* Compare two strings by UTF-16 code units. Returns negative, zero, positive. */
static int utf16_compare(const char *a, const char *b) {
    /* We need to compare based on UTF-16 code units.
       For BMP characters (< 0x10000), UTF-16 unit == code point.
       For supplementary characters, they are represented as surrogate pairs in UTF-16.
       
       Approach: Decode both strings one "UTF-16 unit" at a time conceptually.
       But easier: Convert each character to its UTF-16 representation and compare.
       
       Actually, let's just iterate through both strings, decoding code points,
       and for each code point, get its UTF-16 representation (either single unit or two surrogates).
       Then compare those units.
    */
    
    while (*a && *b) {
        /* Get next UTF-16 unit from a */
        uint32_t ca = decode_utf8_char(&a);
        uint32_t cb = decode_utf8_char(&b);
        
        /* Convert code point to UTF-16 units */
        /* If cp < 0x10000, it's one unit. Else, it's high surrogate then low surrogate. */
        
        /* We need to compare the sequences of UTF-16 code units. */
        
        /* Let's build a small comparison loop that handles this properly. */
        
        /* This is getting complex. Let me use a different approach: 
           expand both to arrays of uint16_t and compare. But that's inefficient.
           
           Better: simulate the comparison. */
        
        /* For simplicity and correctness, let's just convert the remaining parts to UTF-16 and compare. */
        /* Actually, let's do it step by step. */
        
        /* Get first UTF-16 unit for a */
        uint16_t ua1, ua2 = 0;
        int has_ua2 = 0;
        if (ca < 0x10000) {
            ua1 = (uint16_t)ca;
        } else {
            ca -= 0x10000;
            ua1 = (uint16_t)(0xD800 + (ca >> 10));
            ua2 = (uint16_t)(0xDC00 + (ca & 0x3FF));
            has_ua2 = 1;
        }
        
        uint16_t ub1, ub2 = 0;
        int has_ub2 = 0;
        if (cb < 0x10000) {
            ub1 = (uint16_t)cb;
        } else {
            cb -= 0x10000;
            ub1 = (uint16_t)(0xD800 + (cb >> 10));
            ub2 = (uint16_t)(0xDC00 + (cb & 0x3FF));
            has_ub2 = 1;
        }
        
        if (ua1 != ub1) return (int)ua1 - (int)ub1;
        
        if (has_ua2 && !has_ub2) return 1; /* More units means greater if prefix equal? No. */
        if (!has_ua2 && has_ub2) return -1;
        
        if (has_ua2 && has_ub2) {
            if (ua2 != ub2) return (int)ua2 - (int)ub2;
        }
        
        /* Both consumed same number of units, continue */
    }
    
    /* One or both exhausted */
    if (*a == '\0' && *b == '\0') return 0;
    if (*a == '\0') return -1;
    return 1;
}

/* Parse a JSON string. p points to opening quote. Returns allocated decoded string or NULL on error. */
static char *parse_string(const char **p) {
    if (**p != '"') {
        parse_error = 1;
        return NULL;
    }
    (*p)++; /* Skip opening quote */
    
    /* First pass: validate and determine length needed for output buffer.
       Second pass: actually build it. Or do it in one pass with dynamic buffer. */
    
    size_t cap = 16;
    size_t len = 0;
    char *buf = malloc(cap);
    if (!buf) { parse_error = 1; return NULL; }
    
    while (**p != '"') {
        if (**p == '\0' || **p < 0x20) {
            /* Raw control character or premature end */
            free(buf);
            parse_error = 1;
            return NULL;
        }
        
        if (**p == '\\') {
            (*p)++;
            char esc = **p;
            switch (esc) {
                case '"':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '"';
                    break;
                case '\\':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '\\';
                    break;
                case '/':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '/';
                    break;
                case 'b':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '\b';
                    break;
                case 'f':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '\f';
                    break;
                case 'n':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '\n';
                    break;
                case 'r':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '\r';
                    break;
                case 't':
                    if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                    buf[len++] = '\t';
                    break;
                case 'u': {
                    (*p)++;
                    long cp = parse_unicode_escape(p);
                    if (cp < 0) {
                        free(buf);
                        parse_error = 1;
                        return NULL;
                    }
                    
                    /* Check for surrogate pair */
                    if (cp >= 0xD800 && cp <= 0xDBFF) {
                        /* High surrogate, expect \uXXXX low surrogate */
                        if (**p != '\\' || (*p)[1] != 'u') {
                            free(buf);
                            parse_error = 1;
                            return NULL;
                        }
                        (*p) += 2;
                        long lo = parse_unicode_escape(p);
                        if (lo < 0 || lo < 0xDC00 || lo > 0xDFFF) {
                            free(buf);
                            parse_error = 1;
                            return NULL;
                        }
                        /* Combine */
                        uint32_t combined = 0x10000 + ((uint32_t)(cp - 0xD800) << 10) + (uint32_t)(lo - 0xDC00);
                        /* Encode as UTF-8 */
                        if (len + 4 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                        int n = encode_utf8(combined, buf + len);
                        len += n;
                    } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                        /* Lone low surrogate */
                        free(buf);
                        parse_error = 1;
                        return NULL;
                    } else {
                        /* Normal BMP character */
                        if (len + 4 >= cap) { cap *= 2; buf = realloc(buf, cap); }
                        int n = encode_utf8((uint32_t)cp, buf + len);
                        len += n;
                    }
                    break;
                }
                default:
                    free(buf);
                    parse_error = 1;
                    return NULL;
            }
            (*p)++;
        } else {
            /* Regular character - copy raw bytes */
            if (len + 1 >= cap) { cap *= 2; buf = realloc(buf, cap); }
            buf[len++] = **p;
            (*p)++;
        }
    }
    
    if (**p != '"') {
        free(buf);
        parse_error = 1;
        return NULL;
    }
    (*p)++; /* Skip closing quote */
    
    if (len + 1 >= cap) { cap = len + 1; buf = realloc(buf, cap); }
    buf[len] = '\0';
    
    return buf;
}

/* Parse a number. Returns allocated string with exact text. */
static char *parse_number(const char **p) {
    const char *start = *p;
    
    /* Optional minus */
    if (**p == '-') (*p)++;
    
    /* Integer part */
    if (**p == '0') {
        (*p)++;
    } else if (**p >= '1' && **p <= '9') {
        while (**p >= '0' && **p <= '9') (*p)++;
    } else {
        parse_error = 1;
        return NULL;
    }
    
    /* Fractional part */
    if (**p == '.') {
        (*p)++;
        if (!(**p >= '0' && **p <= '9')) {
            parse_error = 1;
            return NULL;
        }
        while (**p >= '0' && **p <= '9') (*p)++;
    }
    
    /* Exponent part */
    if (**p == 'e' || **p == 'E') {
        (*p)++;
        if (**p == '+' || **p == '-') (*p)++;
        if (!(**p >= '0' && **p <= '9')) {
            parse_error = 1;
            return NULL;
        }
        while (**p >= '0' && **p <= '9') (*p)++;
    }
    
    size_t num_len = *p - start;
    char *num_str = malloc(num_len + 1);
    if (!num_str) { parse_error = 1; return NULL; }
    memcpy(num_str, start, num_len);
    num_str[num_len] = '\0';
    
    return num_str;
}

/* Parse an array. */
static JsonValue *parse_array(const char **p) {
    if (**p != '[') {
        parse_error = 1;
        return NULL;
    }
    (*p)++;
    
    skip_ws(p);
    
    if (**p == ']') {
        (*p)++;
        JsonValue *v = calloc(1, sizeof(JsonValue));
        v->type = JSON_ARRAY;
        v->array.items = NULL;
        v->array.count = 0;
        return v;
    }
    
    size_t cap = 4;
    size_t count = 0;
    JsonValue **items = malloc(cap * sizeof(JsonValue*));
    
    while (1) {
        JsonValue *item = parse_value(p);
        if (parse_error) {
            for (size_t i = 0; i < count; i++) free_json_value(items[i]);
            free(items);
            return NULL;
        }
        
        if (count >= cap) {
            cap *= 2;
            items = realloc(items, cap * sizeof(JsonValue*));
        }
        items[count++] = item;
        
        skip_ws(p);
        if (**p == ',') {
            (*p)++;
            skip_ws(p);
            continue;
        } else if (**p == ']') {
            (*p)++;
            break;
        } else {
            for (size_t i = 0; i < count; i++) free_json_value(items[i]);
            free(items);
            parse_error = 1;
            return NULL;
        }
    }
    
    JsonValue *v = calloc(1, sizeof(JsonValue));
    v->type = JSON_ARRAY;
    v->array.items = items;
    v->array.count = count;
    return v;
}

/* Forward declaration */
static JsonValue *parse_value(const char **p);

/* Free a JSON value recursively */
static void free_json_value(JsonValue *v) {
    if (!v) return;
    switch (v->type) {
        case JSON_NUMBER:
            free(v->number_text);
            break;
        case JSON_STRING:
            free(v->string_value);
            break;
        case JSON_ARRAY:
            for (size_t i = 0; i < v->array.count; i++) {
                free_json_value(v->array.items[i]);
            }
            free(v->array.items);
            break;
        case JSON_OBJECT:
            for (size_t i = 0; i < v->object.count; i++) {
                free(v->object.keys[i]);
                free_json_value(v->object.values[i]);
            }
            free(v->object.keys);
            free(v->object.values);
            break;
        default:
            break;
    }
    free(v);
}

/* Parse an object. */
static JsonValue *parse_object(const char **p) {
    if (**p != '{') {
        parse_error = 1;
        return NULL;
    }
    (*p)++;
    
    skip_ws(p);
    
    if (**p == '}') {
        (*p)++;
        JsonValue *v = calloc(1, sizeof(JsonValue));
        v->type = JSON_OBJECT;
        v->object.keys = NULL;
        v->object.values = NULL;
        v->object.count = 0;
        return v;
    }
    
    size_t cap = 4;
    size_t count = 0;
    char **keys = malloc(cap * sizeof(char*));
    JsonValue **values = malloc(cap * sizeof(JsonValue*));
    
    while (1) {
        skip_ws(p);
        if (**p != '"') {
            parse_error = 1;
            goto cleanup_obj;
        }
        
        char *key = parse_string(p);
        if (!key) {
            parse_error = 1;
            goto cleanup_obj;
        }
        
        skip_ws(p);
        if (**p != ':') {
            free(key);
            parse_error = 1;
            goto cleanup_obj;
        }
        (*p)++;
        skip_ws(p);
        
        JsonValue *val = parse_value(p);
        if (!val) {
            free(key);
            parse_error = 1;
            goto cleanup_obj;
        }
        
        /* Check for duplicate key - last wins */
        int found = -1;
        for (size_t i = 0; i < count; i++) {
            if (strcmp(keys[i], key) == 0) {
                found = (int)i;
                break;
            }
        }
        
        if (found >= 0) {
            /* Replace existing value */
            free_json_value(values[found]);
            values[found] = val;
            free(key); /* Old key freed below or we keep new key? Keys are same string content, so we can free new key */
        } else {
            if (count >= cap) {
                cap *= 2;
                keys = realloc(keys, cap * sizeof(char*));
                values = realloc(values, cap * sizeof(JsonValue*));
            }
            keys[count] = key;
            values[count] = val;
            count++;
        }
        
        skip_ws(p);
        if (**p == ',') {
            (*p)++;
            continue;
        } else if (**p == '}') {
            (*p)++;
            break;
        } else {
            parse_error = 1;
            goto cleanup_obj;
        }
    }
    
    JsonValue *v = calloc(1, sizeof(JsonValue));
    v->type = JSON_OBJECT;
    v->object.keys = keys;
    v->object.values = values;
    v->object.count = count;
    return v;

cleanup_obj:
    for (size_t i = 0; i < count; i++) {
        free(keys[i]);
        free_json_value(values[i]);
    }
    free(keys);
    free(values);
    return NULL;
}

/* Parse any JSON value. */
static JsonValue *parse_value(const char **p) {
    skip_ws(p);
    
    if (**p == '\0') {
        parse_error = 1;
        return NULL;
    }
    
    char c = **p;
    
    if (c == '"') {
        char *str = parse_string(p);
        if (!str) return NULL;
        JsonValue *v = calloc(1, sizeof(JsonValue));
        v->type = JSON_STRING;
        v->string_value = str;
        return v;
    } else if (c == '-' || (c >= '0' && c <= '9')) {
        char *num = parse_number(p);
        if (!num) return NULL;
        JsonValue *v = calloc(1, sizeof(JsonValue));
        v->type = JSON_NUMBER;
        v->number_text = num;
        return v;
    } else if (strncmp(*p, "true", 4) == 0) {
        *p += 4;
        JsonValue *v = calloc(1, sizeof(JsonValue));
        v->type = JSON_TRUE;
        return v;
    } else if (strncmp(*p, "false", 5) == 0) {
        *p += 5;
        JsonValue *v = calloc(1, sizeof(JsonValue));
        v->type = JSON_FALSE;
        return v;
    } else if (strncmp(*p, "null", 4) == 0) {
        *p += 4;
        JsonValue *v = calloc(1, sizeof(JsonValue));
        v->type = JSON_NULL;
        return v;
    } else if (c == '[') {
        return parse_array(p);
    } else if (c == '{') {
        return parse_object(p);
    } else {
        parse_error = 1;
        return NULL;
    }
}

/* Output helpers */
static void print_indent(int level) {
    for (int i = 0; i < level; i++) {
        printf("  ");
    }
}

static void print_string_output(const char *s) {
    putchar('"');
    while (*s) {
        unsigned char c = (unsigned char)*s;
        if (c == '"') {
            printf("\\\"");
        } else if (c == '\\') {
            printf("\\\\");
        } else if (c == '\n') {
            printf("\\n");
        } else if (c == '\t') {
            printf("\\t");
        } else if (c == '\r') {
            printf("\\r");
        } else if (c < 0x20) {
            printf("\\u%04x", c);
        } else {
            putchar(c);
        }
        s++;
    }
    putchar('"');
}

static void print_value(JsonValue *v, int level) {
    if (!v) return;
    
    switch (v->type) {
        case JSON_NULL:
            printf("null");
            break;
        case JSON_TRUE:
            printf("true");
            break;
        case JSON_FALSE:
            printf("false");
            break;
        case JSON_NUMBER:
            printf("%s", v->number_text);
            break;
        case JSON_STRING:
            print_string_output(v->string_value);
            break;
        case JSON_ARRAY: {
            if (v->array.count == 0) {
                printf("[]");
                break;
            }
            printf("[\n");
            for (size_t i = 0; i < v->array.count; i++) {
                print_indent(level + 1);
                print_value(v->array.items[i], level + 1);
                if (i < v->array.count - 1) {
                    printf(",\n");
                } else {
                    printf("\n");
                }
            }
            print_indent(level);
            printf("]");
            break;
        }
        case JSON_OBJECT: {
            if (v->object.count == 0) {
                printf("{}");
                break;
            }
            
            /* Sort keys by UTF-16 code units */
            /* Create index array and sort */
            size_t n = v->object.count;
            size_t *indices = malloc(n * sizeof(size_t));
            for (size_t i = 0; i < n; i++) indices[i] = i;
            
            /* Simple insertion sort since we don't have qsort_r easily portable */
            for (size_t i = 1; i < n; i++) {
                size_t j = i;
                while (j > 0 && utf16_compare(v->object.keys[indices[j]], v->object.keys[indices[j-1]]) < 0) {
                    size_t tmp = indices[j];
                    indices[j] = indices[j-1];
                    indices[j-1] = tmp;
                    j--;
                }
            }
            
            printf("{\n");
            for (size_t i = 0; i < n; i++) {
                size_t idx = indices[i];
                print_indent(level + 1);
                print_string_output(v->object.keys[idx]);
                printf(": ");
                print_value(v->object.values[idx], level + 1);
                if (i < n - 1) {
                    printf(",\n");
                } else {
                    printf("\n");
                }
            }
            print_indent(level);
            printf("}");
            
            free(indices);
            break;
        }
    }
}

int main(void) {
    /* Read all stdin */
    size_t cap = 1024;
    size_t len = 0;
    char *input = malloc(cap);
    if (!input) {
        printf("ERR\n");
        return 0;
    }
    
    int c;
    while ((c = getchar()) != EOF) {
        if (len + 1 >= cap) {
            cap *= 2;
            input = realloc(input, cap);
            if (!input) {
                printf("ERR\n");
                return 0;
            }
        }
        input[len++] = (char)c;
    }
    input[len] = '\0';
    
    const char *p = input;
    skip_ws(&p);
    
    if (*p == '\0') {
        printf("ERR\n");
        free(input);
        return 0;
    }
    
    JsonValue *root = parse_value(&p);
    
    if (parse_error || !root) {
        printf("ERR\n");
        free(input);
        return 0;
    }
    
    /* Check for trailing garbage */
    skip_ws(&p);
    if (*p != '\0') {
        free_json_value(root);
        printf("ERR\n");
        free(input);
        return 0;
    }
    
    print_value(root, 0);
    printf("\n");
    
    free_json_value(root);
    free(input);
    return 0;
}
