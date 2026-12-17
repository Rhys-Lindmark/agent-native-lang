#include <stdio.h>
#include <ctype.h>
#include <string.h>
#include <stdbool.h>
#include <stdlib.h>

typedef enum {
    TOK_ID,
    TOK_INT,
    TOK_STR,
    TOK_OP,
    TOK_ERR
} TokenKind;

typedef struct {
    TokenKind kind;
    int col;
    const char *text;
    size_t len;
} Token;

static void print_token(const Token *tok) {
    printf("%s:", tok->kind == TOK_ID ? "ID" :
           tok->kind == TOK_INT ? "INT" :
           tok->kind == TOK_STR ? "STR" :
           tok->kind == TOK_OP ? "OP" : "ERR");
    for (size_t i = 0; i < tok->len; i++) {
        putchar(tok->text[i]);
    }
}

static bool is_id_char(int c) {
    return isalnum(c) || c == '_';
}

static bool is_op_char(int c) {
    const char *ops = "=<>!&|+-*/(){};";
    return strchr(ops, c) != NULL;
}

static bool match_op(const char *s, size_t pos, const char **op, size_t *len) {
    const char *ops[] = {"==", "!=", "<=", ">=", "&&", "||", "=", "!", "<", ">", "+", "-", "*", "/", "(", ")", "{", "}", ";"};
    size_t op_count = sizeof(ops)/sizeof(ops[0]);

    for (size_t i = 0; i < op_count; i++) {
        size_t oplen = strlen(ops[i]);
        if (strncmp(s + pos, ops[i], oplen) == 0) {
            *op = ops[i];
            *len = oplen;
            return true;
        }
    }
    return false;
}

static void tokenize_line(const char *line, size_t len) {
    size_t pos = 0;
    bool has_tokens = false;

    while (pos < len) {
        // Skip whitespace
        while (pos < len && (line[pos] == ' ' || line[pos] == '\t')) {
            pos++;
        }
        if (pos >= len) break;

        Token tok = {0};
        tok.col = pos + 1; // 1-based column

        // Check for ID
        if (isalpha(line[pos]) || line[pos] == '_') {
            tok.kind = TOK_ID;
            tok.text = line + pos;
            while (pos < len && is_id_char(line[pos])) {
                pos++;
            }
            tok.len = pos - (tok.text - line);
            print_token(&tok);
            has_tokens = true;
            continue;
        }

        // Check for INT
        if (isdigit(line[pos])) {
            tok.kind = TOK_INT;
            tok.text = line + pos;
            size_t start = pos;
            while (pos < len && isdigit(line[pos])) {
                pos++;
            }
            tok.len = pos - (tok.text - line);

            // Check if followed by letter or underscore (error)
            if (pos < len && (isalpha(line[pos]) || line[pos] == '_')) {
                printf("ERR %d\n", (int)(start + 1));
                return;
            }
            print_token(&tok);
            has_tokens = true;
            continue;
        }

        // Check for STR
        if (line[pos] == '"') {
            tok.kind = TOK_STR;
            tok.text = line + pos;
            pos++;
            bool escaped = false;
            bool found_closing = false;

            while (pos < len) {
                if (escaped) {
                    if (line[pos] == '"' || line[pos] == '\\' || line[pos] == 'n' || line[pos] == 't') {
                        pos++;
                        escaped = false;
                    } else {
                        printf("ERR %d\n", (int)(pos));
                        return;
                    }
                } else {
                    if (line[pos] == '\\') {
                        escaped = true;
                        pos++;
                    } else if (line[pos] == '"') {
                        pos++;
                        found_closing = true;
                        break;
                    } else {
                        pos++;
                    }
                }
            }

            if (!found_closing) {
                printf("ERR %d\n", (int)tok.col);
                return;
            }
            tok.len = pos - (tok.text - line);
            print_token(&tok);
            has_tokens = true;
            continue;
        }

        // Check for OP
        const char *op_str = NULL;
        size_t op_len = 0;
        if (match_op(line, pos, &op_str, &op_len)) {
            tok.kind = TOK_OP;
            tok.text = line + pos;
            tok.len = op_len;
            pos += op_len;
            print_token(&tok);
            has_tokens = true;
            continue;
        }

        // Any other character is an error
        printf("ERR %d\n", (int)tok.col);
        return;
    }

    if (has_tokens) {
        putchar('\n');
    } else {
        // Empty line or only whitespace
    }
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        // Remove newline if present
        if (len > 0 && line[len - 1] == '\n') {
            line[--len] = '\0';
        }

        // Skip empty lines or lines with only spaces/tabs
        bool all_ws = true;
        for (size_t i = 0; i < len; i++) {
            if (!isspace(line[i])) {
                all_ws = false;
                break;
            }
        }
        if (all_ws) continue;

        tokenize_line(line, len);
    }

    free(line);
    return 0;
}
