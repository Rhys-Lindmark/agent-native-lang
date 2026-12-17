```c
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>
#include <errno.h>

/* JSON Value types */
typedef enum {
    JSON_NULL,
    JSON_TRUE,
    JSON_FALSE,
    JSON_NUMBER,
    JSON_STRING,
    JSON_ARRAY,
    JSON_OBJECT
} json_type;

typedef struct json_value json_value;

typedef struct {
    char *key;       /* UTF-8 encoded key */
    json_value *val;
} json_member;

struct json_value {
    json_type type;
    union {
        char *str;          /* For STRING: decoded UTF-8 string (null-terminated) */
        char *num_text;     /* For NUMBER: original text representation */
        struct {
            json_value **items;
            size_t count;
            size_t capacity;
        } arr;
        struct {
            json_member *members;
            size_t count;
            size_t capacity;
        } obj;
    } data;
};

/* Parser state */
typedef struct {
    const char *input;
    size_t pos;
    size_t len;
    int error;
} parser_state;

/* Forward declarations */
static json_value *parse_value(parser_state *ps);
static void free_json(json_value *v);
static int is_valid_utf8(const char *s);
static size_t utf8_codepoint_count(const char *s);
static uint16_t get_utf16_unit_at(const char *s, size_t cp_index);
static int compare_utf16_keys(const void *a, const void *b);
static void print_indent(int level);
static void print_string(const char *s);
static void print_value(json_value *v, int indent_level);

/* Helper: skip whitespace */
static void skip_ws(parser_state *ps) {
    while (ps->pos < ps->len && 
           (ps->input[ps->pos] == ' ' || ps->input[ps->pos] == '\t' ||
            ps->input[ps->pos] == '\r' || ps->input[ps->pos] == '\n')) {
        ps->pos++;
    }
}

/* Helper: peek at current char */
static char peek(parser_state *ps) {
    if (ps->pos >= ps->len) return '\0';
    return ps->input[ps->pos];
}

/* Helper: consume one char */
static char consume(parser_state *ps) {
    if (ps->pos >= ps->len) {
        ps->error = 1;
        return '\0';
    }
    return ps->input[ps->pos++];
}

/* Parse a number */
static char *parse_number(parser_state *ps) {
    size_t start = ps->pos;
    
    /* Optional minus */
    if (peek(ps) == '-') {
        consume(ps);
    }
    
    /* Integer part */
    if (ps->pos >= ps->len) { ps->error = 1; return NULL; }
    char c = peek(ps);
    if (c == '0') {
        consume(ps);
        /* After leading zero, must not be digit */
        if (ps->pos < ps->len && isdigit((unsigned char)peek(ps))) {
            ps->error = 1; return NULL;
        }
    } else if (c >= '1' && c <= '9') {
        while (ps->pos < ps->len && isdigit((unsigned char)peek(ps))) {
            consume(ps);
        }
    } else {
        ps->error = 1; return NULL;
    }
    
    /* Fractional part */
    if (ps->pos < ps->len && peek(ps) == '.') {
        consume(ps);
        if (ps->pos >= ps->len || !isdigit((unsigned char)peek(ps))) {
            ps->error = 1; return NULL;
        }
        while (ps->pos < ps->len && isdigit((unsigned char)peek(ps))) {
            consume(ps);
        }
    }
    
    /* Exponent part */
    if (ps->pos < ps->len && (peek(ps) == 'e' || peek(ps) == 'E')) {
        consume(ps);
        if (ps->pos < ps->len && (peek(ps) == '+' || peek(ps) == '-')) {
            consume(ps);
        }
        if (ps->pos >= ps->len || !isdigit((unsigned char)peek(ps))) {
            ps->error = 1; return NULL;
        }
        while (ps->pos < ps->len && isdigit((unsigned char)peek(ps))) {
            consume(ps);
        }
    }
    
    size_t num_len = ps->pos - start;
    char *num_str = malloc(num_len + 1);
    if (!num_str) { ps->error = 1; return NULL; }
    memcpy(num_str, ps->input + start, num_len);
    num_str[num_len] = '\0';
    return num_str;
}

/* Decode a single hex digit to value */
static int hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* Append code point to dynamic buffer as UTF-8 */
static void append_cp_to_buf(char **buf, size_t *len, size_t *cap, uint32_t cp) {
    /* Encode UTF-8 */
    unsigned char bytes[4];
    int n = 0;
    if (cp < 0x80) {
        bytes[n++] = (unsigned char)cp;
    } else if (cp < 0x800) {
        bytes[n++] = (unsigned char)(0xC0 | (cp >> 6));
        bytes[n++] = (unsigned char)(0x80 | (cp & 0x3F));
    } else if (cp < 0x10000) {
        bytes[n++] = (unsigned char)(0xE0 | (cp >> 12));
        bytes[n++] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F));
        bytes[n++] = (unsigned char)(0x80 | (cp & 0x3F));
    } else if (cp < 0x110000) {
        bytes[n++] = (unsigned char)(0xF0 | (cp >> 18));
        bytes[n++] = (unsigned char)(0x80 | ((cp >> 12) & 0x3F));
        bytes[n++] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F));
        bytes[n++] = (unsigned char)(0x80 | (cp & 0x3F));
    } else {
        /* Invalid code point, shouldn't happen with proper surrogate handling */
        return;
    }
    
    while (*len + n + 1 > *cap) {
        *cap = *cap ? *cap * 2 : 64;
        *buf = realloc(*buf, *cap);
        if (!*buf) {
            fprintf(stderr, "OOM\n");
            exit(1);
        }
    }
    for (int i = 0; i < n; i++) {
        (*buf)[(*len)++] = (char)bytes[i];
    }
    (*buf)[*len] = '\0';
}

/* Parse a string */
static char *parse_string(parser_state *ps) {
    if (consume(ps) != '"') { ps->error = 1; return NULL; }
    
    char *buf = NULL;
    size_t len = 0, cap = 0;
    
    while (ps->pos < ps->len) {
        char c = consume(ps);
        if (c == '"') {
            break;
        }
        
        if (c == '\\') {
            if (ps->pos >= ps->len) { ps->error = 1; goto fail; }
            char esc = consume(ps);
            switch (esc) {
                case '"': append_cp_to_buf(&buf, &len, &cap, 0x22); break;
                case '\\': append_cp_to_buf(&buf, &len, &cap, 0x5C); break;
                case '/': append_cp_to_buf(&buf, &len, &cap, 0x2F); break;
                case 'b': append_cp_to_buf(&buf, &len, &cap, 0x08); break;
                case 'f': append_cp_to_buf(&buf, &len, &cap, 0x0C); break;
                case 'n': append_cp_to_buf(&buf, &len, &cap, 0x0A); break;
                case 'r': append_cp_to_buf(&buf, &len, &cap, 0x0D); break;
                case 't': append_cp_to_buf(&buf, &len, &cap, 0x09); break;
                case 'u': {
                    /* Read 4 hex digits */
                    uint32_t cp = 0;
                    for (int i = 0; i < 4; i++) {
                        if (ps->pos >= ps->len) { ps->error = 1; goto fail; }
                        char h = consume(ps);
                        int hv = hex_val(h);
                        if (hv < 0) { ps->error = 1; goto fail; }
                        cp = (cp << 4) | hv;
                    }
                    
                    /* Check for surrogate pairs */
                    if (cp >= 0xD800 && cp <= 0xDBFF) {
                        /* High surrogate, expect low surrogate */
                        if (ps->pos + 1 < ps->len && ps->input[ps->pos] == '\\' && ps->input[ps->pos+1] == 'u') {
                            size_t saved_pos = ps->pos;
                            ps->pos += 2; /* skip \u */
                            uint32_t lo = 0;
                            int ok = 1;
                            for (int i = 0; i < 4; i++) {
                                if (ps->pos >= ps->len) { ok = 0; break; }
                                char h = consume(ps);
                                int hv = hex_val(h);
                                if (hv < 0) { ok = 0; break; }
                                lo = (lo << 4) | hv;
                            }
                            if (ok && lo >= 0xDC00 && lo <= 0xDFFF) {
                                /* Valid surrogate pair */
                                uint32_t combined = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                                append_cp_to_buf(&buf, &len, &cap, combined);
                            } else {
                                /* Invalid low surrogate or malformed, treat high as unpaired */
                                ps->pos = saved_pos;
                                /* Output replacement or just the high surrogate? 
                                   Per task: unpaired surrogate becomes \uDXXX in output.
                                   We need to store it somehow. But our internal representation is UTF-8.
                                   Unpaired surrogates cannot be represented in valid UTF-8.
                                   
                                   Let's reconsider: The task says decode escapes including surrogate pairs.
                                   If we have an unpaired surrogate, what do we do during parsing?
                                   RFC 8259 allows lone surrogates in strings via \uDXXX.
                                   When re-encoding, they become \uDXXX.
                                   
                                   So internally, we should preserve them. Since UTF-8 can't represent them,
                                   we could use a special marker or handle differently.
                                   
                                   Alternative approach: keep the raw parsed string but mark positions of surrogates?
                                   That's complex.
                                   
                                   Better: During parsing, if we encounter a lone surrogate, we can encode it 
                                   using CESU-8 style (which is invalid UTF-8) or use a private range.
                                   
                                   Actually, let's think about this differently. The requirement is to decode
                                   and then re-encode. Lone surrogates should remain as \uDXXX in output.
                                   
                                   One way: Store the string as a sequence of "code units" rather than UTF-8?
                                   No, that complicates everything.
                                   
                                   Another way: Use WTF-8 (UTF-8 encoding of all Unicode scalar values including surrogates).
                                   WTF-8 encodes surrogates D800-DFFF as 3-byte sequences E0-EF...
                                   This is technically invalid UTF-8 but commonly used for such purposes.
                                   
                                   Let's use WTF-8 internally. It preserves round-tripability.
                                 */
                                append_cp_to_buf(&buf, &len, &cap, cp);
                            }
                        } else {
                            /* No following \u, lone high surrogate */
                            append_cp_to_buf(&buf, &len, &cap, cp);
                        }
                    } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                        /* Lone low surrogate */
                        append_cp_to_buf(&buf, &len, &cap, cp);
                    } else {
                        /* Normal BMP character */
                        append_cp_to_buf(&buf, &len, &cap, cp);
                    }
                    break;
                }
                default:
                    /* Unknown escape */
                    ps->error = 1;
                    goto fail;
            }
        } else if ((unsigned char)c < 0x20) {
            /* Raw control character */
            ps->error = 1;
            goto fail;
        } else {
            append_cp_to_buf(&buf, &len, &cap, (uint32_t)(unsigned char)c);
        }
    }
    
    if (ps->pos >= ps->len && buf == NULL) {
        /* Didn't find closing quote */
        ps->error = 1;
        goto fail;
    }
    
    /* Ensure buf is allocated even if empty */
    if (!buf) {
        buf = malloc(1);
        if (buf) buf[0] = '\0';
    }
    
    return buf;

fail:
    free(buf);
    return NULL;
}

/* Parse array */
static json_value *parse_array(parser_state *ps) {
    if (consume(ps) != '[') { ps->error = 1; return NULL; }
    
    json_value *arr = calloc(1, sizeof(json_value));
    if (!arr) { ps->error = 1; return NULL; }
    arr->type = JSON_ARRAY;
    arr->data.arr.capacity = 4;
    arr->data.arr.items = malloc(arr->data.arr.capacity * sizeof(json_value*));
    if (!arr->data.arr.items) {
        free(arr);
        ps->error = 1;
        return NULL;
    }
    
    skip_ws(ps);
    if (peek(ps) == ']') {
        consume(ps);
        return arr;
    }
    
    while (1) {
        json_value *item = parse_value(ps);
        if (ps->error) {
            free_json(item);
            free_json(arr);
            return NULL;
        }
        
        if (arr->data.arr.count >= arr->data.arr.capacity) {
            arr->data.arr.capacity *= 2;
            arr->data.arr.items = realloc(arr->data.arr.items, arr->data.arr.capacity * sizeof(json_value*));
            if (!arr->data.arr.items) {
                free_json(item);
                free_json(arr);
                ps->error = 1;
                return NULL;
            }
        }
        arr->data.arr.items[arr->data.arr.count++] = item;
        
        skip_ws(ps);
        if (peek(ps) == ',') {
            consume(ps);
            skip_ws(ps);
            continue;
        } else if (peek(ps) == ']') {
            consume(ps);
            break;
        } else {
            free_json(arr);
            ps->error = 1;
            return NULL;
        }
    }
    
    return arr;
}

/* Parse object */
static json_value *parse_object(parser_state *ps) {
    if (consume(ps) != '{') { ps->error = 1; return NULL; }
    
    json_value *obj = calloc(1, sizeof(json_value));
    if (!obj) { ps->error = 1; return NULL; }
    obj->type = JSON_OBJECT;
    obj->data.obj.capacity = 4;
    obj->data.obj.members = malloc(obj->data.obj.capacity * sizeof(json_member));
    if (!obj->data.obj.members) {
        free(obj);
        ps->error = 1;
        return NULL;
    }
    
    skip_ws(ps);
    if (peek(ps) == '}') {
        consume(ps);
        return obj;
    }
    
    while (1) {
        skip_ws(ps);
        if (peek(ps) != '"') {
            free_json(obj);
            ps->error = 1;
            return NULL;
        }
        
        char *key = parse_string(ps);
        if (ps->error || !key) {
            free(key);
            free_json(obj);
            return NULL;
        }
        
        skip_ws(ps);
        if (consume(ps) != ':') {
            free(key);
            free_json(obj);
            ps->error = 1;
            return NULL;
        }
        
        skip_ws(ps);
        json_value *val = parse_value(ps);
        if (ps->error || !val) {
            free(val);
            free(key);
            free_json(obj);
            return NULL;
        }
        
        /* Check for duplicate key - last wins */
        int found = 0;
        for (size_t i = 0; i < obj->data.obj.count; i++) {
            if (strcmp(obj->data.obj.members[i].key, key) == 0) {
                /* Replace existing */
                free_json(obj->data.obj.members[i].val);
                obj->data.obj.members[i].val = val;
                free(key); /* Don't need new key, old one stays */
                found = 1;
                break;
            }
        }
        
        if (!found) {
            if (obj->data.obj.count >= obj->data.obj.capacity) {
                obj->data.obj.capacity *= 2;
                obj->data.obj.members = realloc(obj->data.obj.members, obj->data.obj.capacity * sizeof(json_member));
                if (!obj->data.obj.members) {
                    free(key);
                    free_json(val);
                    free_json(obj);
                    ps->error = 1;
                    return NULL;
                }
            }
            obj->data.obj.members[obj->data.obj.count].key = key;
            obj->data.obj.members[obj->data.obj.count].val = val;
            obj->data.obj.count++;
        }
        
        skip_ws(ps);
        if (peek(ps) == ',') {
            consume(ps);
            skip_ws(ps);
            continue;
        } else if (peek(ps) == '}') {
            consume(ps);
            break;
        } else {
            free_json(obj);
            ps->error = 1;
            return NULL;
        }
    }
    
    return obj;
}

/* Parse value */
static json_value *parse_value(parser_state *ps) {
    skip_ws(ps);
    if (ps->pos >= ps->len) {
        ps->error = 1;
        return NULL;
    }
    
    char c = peek(ps);
    json_value *v = calloc(1, sizeof(json_value));
    if (!v) { ps->error = 1; return NULL; }
    
    if (c == '{') {
        free(v);
        return parse_object(ps);
    } else if (c == '[') {
        free(v);
        return parse_array(ps);
    } else if (c == '"') {
        v->type = JSON_STRING;
        v->data.str = parse_string(ps);
        if (ps->error || !v->data.str) {
            free(v->data.str);
            free(v);
            return NULL;
        }
        return v;
    } else if (c == 't') {
        if (ps->pos + 3 < ps->len && memcmp(ps->input + ps->pos, "true", 4) == 0) {
            ps->pos += 4;
            v->type = JSON_TRUE;
            return v;
        }
        free(v);
        ps->error = 1;
        return NULL;
    } else if (c == 'f') {
        if (ps->pos + 4 < ps->len && memcmp(ps->input + ps->pos, "false", 5) == 0) {
            ps->pos += 5;
            v->type = JSON_FALSE;
            return v;
        }
        free(v);
        ps->error = 1;
        return NULL;
    } else if (c == 'n') {
        if (ps->pos + 3 < ps->len && memcmp(ps->input + ps->pos, "null", 4) == 0) {
            ps->pos += 4;
            v->type = JSON_NULL;
            return v;
        }
        free(v);
        ps->error = 1;
        return NULL;
    } else if (c == '-' || (c >= '0' && c <= '9')) {
        v->type = JSON_NUMBER;
        v->data.num_text = parse_number(ps);
        if (ps->error || !v->data.num_text) {
            free(v->data.num_text);
            free(v);
            return NULL;
        }
        return v;
    } else {
        free(v);
        ps->error = 1;
        return NULL;
    }
}

/* Free JSON tree */
static void free_json(json_value *v) {
    if (!v) return;
    
    switch (v->type) {
        case JSON_STRING:
            free(v->data.str);
            break;
        case JSON_NUMBER:
            free(v->data.num_text);
            break;
        case JSON_ARRAY:
            for (size_t i = 0; i < v->data.arr.count; i++) {
                free_json(v->data.arr.items[i]);
            }
            free(v->data.arr.items);
            break;
        case JSON_OBJECT:
            for (size_t i = 0; i < v->data.obj.count; i++) {
                free(v->data.obj.members[i].key);
                free_json(v->data.obj.members[i].val);
            }
            free(v->data.obj.members);
            break;
        default:
            break;
    }
    free(v);
}

/* Count UTF-16 code units in a WTF-8 string */
static size_t utf16_length(const char *s) {
    size_t count = 0;
    while (*s) {
        unsigned char c = (unsigned char)*s;
        uint32_t cp;
        int bytes;
        
        if (c < 0x80) {
            cp = c;
            bytes = 1;
        } else if ((c & 0xE0) == 0xC0) {
            cp = c & 0x1F;
            bytes = 2;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else if ((c & 0xF0) == 0xE0) {
            cp = c & 0x0F;
            bytes = 3;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else if ((c & 0xF8) == 0xF0) {
            cp = c & 0x07;
            bytes = 4;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else {
            /* Invalid, skip */
            s++;
            continue;
        }
        
        s++; /* Move past last byte */
        
        if (cp >= 0x10000) {
            count += 2; /* Surrogate pair */
        } else {
            count += 1;
        }
    }
    return count;
}

/* Get the nth UTF-16 code unit from a WTF-8 string */
static uint16_t get_utf16_unit(const char *s, size_t index) {
    size_t cur = 0;
    while (*s) {
        unsigned char c = (unsigned char)*s;
        uint32_t cp;
        int bytes;
        
        if (c < 0x80) {
            cp = c;
            bytes = 1;
        } else if ((c & 0xE0) == 0xC0) {
            cp = c & 0x1F;
            bytes = 2;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else if ((c & 0xF0) == 0xE0) {
            cp = c & 0x0F;
            bytes = 3;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else if ((c & 0xF8) == 0xF0) {
            cp = c & 0x07;
            bytes = 4;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else {
            s++;
            continue;
        }
        
        s++; /* Move past last byte */
        
        if (cp >= 0x10000) {
            uint32_t v = cp - 0x10000;
            uint16_t hi = 0xD800 + (v >> 10);
            uint16_t lo = 0xDC00 + (v & 0x3FF);
            
            if (cur == index) return hi;
            cur++;
            if (cur == index) return lo;
            cur++;
        } else {
            if (cur == index) return (uint16_t)cp;
            cur++;
        }
    }
    return 0;
}

/* Compare two keys by UTF-16 code units */
static int compare_utf16_keys(const void *a, const void *b) {
    const json_member *ma = (const json_member *)a;
    const json_member *mb = (const json_member *)b;
    
    const char *sa = ma->key;
    const char *sb = mb->key;
    
    size_t la = utf16_length(sa);
    size_t lb = utf16_length(sb);
    size_t minl = la < lb ? la : lb;
    
    for (size_t i = 0; i < minl; i++) {
        uint16_t ua = get_utf16_unit(sa, i);
        uint16_t ub = get_utf16_unit(sb, i);
        if (ua != ub) {
            return (int)ua - (int)ub;
        }
    }
    
    if (la != lb) {
        return (int)la - (int)lb;
    }
    
    return 0;
}

/* Print indentation */
static void print_indent(int level) {
    for (int i = 0; i < level; i++) {
        printf("  ");
    }
}

/* Print a string value with proper escaping */
static void print_string(const char *s) {
    putchar('"');
    while (*s) {
        unsigned char c = (unsigned char)*s;
        uint32_t cp;
        int bytes;
        
        if (c < 0x80) {
            cp = c;
            bytes = 1;
        } else if ((c & 0xE0) == 0xC0) {
            cp = c & 0x1F;
            bytes = 2;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else if ((c & 0xF0) == 0xE0) {
            cp = c & 0x0F;
            bytes = 3;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else if ((c & 0xF8) == 0xF0) {
            cp = c & 0x07;
            bytes = 4;
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
            s++;
            cp = (cp << 6) | (*s & 0x3F);
        } else {
            /* Invalid byte, shouldn't happen with well-formed input */
            putchar('?');
            s++;
            continue;
        }
        
        s++; /* Move past last byte */
        
        /* Check for surrogates */
        if (cp >= 0xD800 && cp <= 0xDFFF) {
            /* Unpaired surrogate */
            printf("\\u%04x", cp);
        } else if (cp < 0x20) {
            /* Control characters */
            switch (cp) {
                case 0x08: printf("\\b"); break;
                case 0x09: printf("\\t"); break;
                case 0x0A: printf("\\n"); break;
                case 0x0C: printf("\\f"); break;
                case 0x0D: printf("\\r"); break;
                default: printf("\\u%04x", cp); break;
            }
        } else if (cp == 0x22) {
            printf("\\\"");
        } else if (cp == 0x5C) {
            printf("\\\\");
        } else {
            /* Print as UTF-8 */
            /* Re-encode cp to UTF-8 */
            if (cp < 0x80) {
                putchar((char)cp);
            } else if (cp < 0x800) {
                putchar((char)(0xC0 | (cp >> 6)));
                putchar((char)(0x80 | (cp & 0x3F)));
            } else if (cp < 0x10000) {
                putchar((char)(0xE0 | (cp >> 12)));
                putchar((char)(0x80 | ((cp >> 6) & 0x3F)));
                putchar((char)(0x80 | (cp & 0x3F)));
            } else {
                putchar((char)(0xF0 | (cp >> 18)));
                putchar((char)(0x80 | ((cp >> 12) & 0x3F)));
                putchar((char)(0x80 | ((cp >> 6) & 0x3F)));
                putchar((char)(0x80 | (cp & 0x3F)));
            }
        }
    }
    putchar('"');
}

/* Print a JSON value */
static void print_value(json_value *v, int indent_level) {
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
            printf("%s", v->data.num_text);
            break;
        case JSON_STRING:
            print_string(v->data.str);
            break;
        case JSON_ARRAY: {
            if (v->data.arr.count == 0) {
                printf("[]");
            } else {
                printf("[\n");
                for (size_t i = 0; i < v->data.arr.count; i++) {
                    print_indent(indent_level + 1);
                    print_value(v->data.arr.items[i], indent_level + 1);
                    if (i < v->data.arr.count - 1) {
                        printf(",");
                    }
                    printf("\n");
                }
                print_indent(indent_level);
                printf("]");
            }
            break;
        }
        case JSON_OBJECT: {
            if (v->data.obj.count == 0) {
                printf("{}");
            } else {
                /* Sort members by key */
                qsort(v->data.obj.members, v->data.obj.count, sizeof(json_member), compare_utf16_keys);
                
                printf("{\n");
                for (size_t i = 0; i < v->data.obj.count; i++) {
                    print_indent(indent_level + 1);
                    print_string(v->data.obj.members[i].key);
                    printf(": ");
                    print_value(v->data.obj.members[i].val, indent_level + 1);
                    if (i < v->data.obj.count - 1) {
                        printf(",");
                    }
                    printf("\n");
                }
                print_indent(indent_level);
                printf("}");
            }
            break;
        }
    }
}

int main(void) {
    /* Read all stdin into memory */
