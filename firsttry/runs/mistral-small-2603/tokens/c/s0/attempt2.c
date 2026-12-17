#include <stdio.h>
#include <ctype.h>
#include <stdbool.h>
#include <string.h>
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

static bool is_id_start(char c) {
    return isalpha(c) || c == '_';
}

static bool is_id_char(char c) {
    return isalnum(c) || c == '_';
}

static bool is_op_char(char c) {
    return c == '+' || c == '-' || c == '*' || c == '/' ||
           c == '<' || c == '>' || c == '=' || c == '!' ||
           c == '(' || c == ')' || c == '{' || c == '}' ||
           c == ';' || c == '&' || c == '|';
}

static bool is_op_pair(const char *s, char c1, char c2) {
    return s[0] == c1 && s[1] == c2;
}

static Token next_token(const char *line, size_t pos) {
    char c = line[pos];

    // ID token
    if (is_id_start(c)) {
        size_t start = pos;
        while (is_id_char(line[pos])) pos++;
        return (Token){TOK_ID, (int)(start + 1), line + start, pos - start};
    }

    // INT token
    if (isdigit(c)) {
        size_t start = pos;
        while (isdigit(line[pos])) pos++;
        if (is_id_start(line[pos])) {
            return (Token){TOK_ERR, (int)(pos + 1), NULL, 0};
        }
        return (Token){TOK_INT, (int)(start + 1), line + start, pos - start};
    }

    // STR token
    if (c == '"') {
        size_t start = pos;
        pos++;
        while (line[pos] != '"') {
            if (line[pos] == '\\') {
                pos++;
                if (pos >= strlen(line) || (line[pos] != '"' && line[pos] != '\\' && line[pos] != 'n' && line[pos] != 't')) {
                    return (Token){TOK_ERR, (int)(pos + 1), NULL, 0};
                }
            }
            pos++;
            if (pos >= strlen(line)) {
                return (Token){TOK_ERR, (int)(start + 1), NULL, 0};
            }
        }
        pos++;
        return (Token){TOK_STR, (int)(start + 1), line + start, pos - start};
    }

    // OP token
    if (is_op_char(c)) {
        size_t start = pos;
        if (is_op_pair(line + pos, '=', '=') ||
            is_op_pair(line + pos, '!', '=') ||
            is_op_pair(line + pos, '<', '=') ||
            is_op_pair(line + pos, '>', '=') ||
            is_op_pair(line + pos, '&', '&') ||
            is_op_pair(line + pos, '|', '|')) {
            pos += 2;
        } else {
            pos++;
        }
        return (Token){TOK_OP, (int)(start + 1), line + start, pos - start};
    }

    // Error token for unexpected character
    return (Token){TOK_ERR, (int)(pos + 1), NULL, 0};
}

static void process_line(const char *line) {
    size_t len = strlen(line);
    size_t pos = 0;

    // Skip leading whitespace
    while (pos < len && (line[pos] == ' ' || line[pos] == '\t')) pos++;
    if (pos >= len) return; // empty line or only whitespace

    bool first_token = true;
    while (pos < len) {
        // Skip whitespace between tokens
        while (pos < len && (line[pos] == ' ' || line[pos] == '\t')) pos++;
        if (pos >= len) break;

        Token tok = next_token(line, pos);
        if (tok.kind == TOK_ERR) {
            printf("ERR %d\n", tok.col);
            return;
        }

        if (!first_token) {
            printf(" ");
        }
        first_token = false;

        switch (tok.kind) {
            case TOK_ID:
                printf("ID:");
                break;
            case TOK_INT:
                printf("INT:");
                break;
            case TOK_STR:
                printf("STR:");
                break;
            case TOK_OP:
                printf("OP:");
                break;
            case TOK_ERR:
                // Shouldn't happen as we check above
                break;
        }
        printf("%.*s", (int)tok.len, tok.text);
        pos += tok.len;
    }
    printf("\n");
}

int main(void) {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;

    while ((read = getline(&line, &len, stdin)) != -1) {
        // Remove trailing newline if present
        if (read > 0 && line[read - 1] == '\n') {
            line[read - 1] = '\0';
            read--;
        }
        process_line(line);
    }

    free(line);
    return 0;
}
