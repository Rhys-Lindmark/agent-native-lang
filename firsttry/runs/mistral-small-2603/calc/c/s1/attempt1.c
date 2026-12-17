#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    const char *start;
    const char *pos;
    size_t len;
} Tokenizer;

typedef enum {
    TOK_NUMBER,
    TOK_PLUS,
    TOK_MINUS,
    TOK_MUL,
    TOK_DIV,
    TOK_MOD,
    TOK_LPAREN,
    TOK_RPAREN,
    TOK_EOF,
    TOK_INVALID
} TokenType;

typedef struct {
    TokenType type;
    long long value;
} Token;

static void tokenizer_init(Tokenizer *t, const char *input) {
    t->start = input;
    t->pos = input;
    t->len = strlen(input);
}

static bool is_eof(Tokenizer *t) {
    return t->pos >= t->start + t->len;
}

static void skip_whitespace(Tokenizer *t) {
    while (!is_eof(t) && isspace((unsigned char)*t->pos)) {
        t->pos++;
    }
}

static Token next_token(Tokenizer *t) {
    skip_whitespace(t);
    if (is_eof(t)) {
        return (Token){TOK_EOF, 0};
    }

    char c = *t->pos;
    if (isdigit((unsigned char)c)) {
        long long value = 0;
        while (!is_eof(t) && isdigit((unsigned char)*t->pos)) {
            value = value * 10 + (*t->pos - '0');
            t->pos++;
        }
        return (Token){TOK_NUMBER, value};
    }

    t->pos++;
    switch (c) {
        case '+': return (Token){TOK_PLUS, 0};
        case '-': return (Token){TOK_MINUS, 0};
        case '*': return (Token){TOK_MUL, 0};
        case '/': return (Token){TOK_DIV, 0};
        case '%': return (Token){TOK_MOD, 0};
        case '(': return (Token){TOK_LPAREN, 0};
        case ')': return (Token){TOK_RPAREN, 0};
        default: return (Token){TOK_INVALID, 0};
    }
}

static Token peek_token(Tokenizer *t) {
    Tokenizer saved = *t;
    Token tok = next_token(t);
    *t = saved;
    return tok;
}

static bool expect_token(Tokenizer *t, TokenType expected) {
    Token tok = next_token(t);
    return tok.type == expected;
}

static bool match_token(Tokenizer *t, TokenType expected) {
    Tokenizer saved = *t;
    Token tok = next_token(t);
    if (tok.type == expected) {
        return true;
    }
    *t = saved;
    return false;
}

static long long parse_expr(Tokenizer *t);
static long long parse_term(Tokenizer *t);
static long long parse_unary(Tokenizer *t);
static long long parse_atom(Tokenizer *t);

static long long parse_expr(Tokenizer *t) {
    long long result = parse_term(t);
    while (true) {
        TokenType op = peek_token(t).type;
        if (op == TOK_PLUS) {
            expect_token(t, TOK_PLUS);
            result += parse_term(t);
        } else if (op == TOK_MINUS) {
            expect_token(t, TOK_MINUS);
            result -= parse_term(t);
        } else {
            break;
        }
    }
    return result;
}

static long long parse_term(Tokenizer *t) {
    long long result = parse_unary(t);
    while (true) {
        TokenType op = peek_token(t).type;
        if (op == TOK_MUL) {
            expect_token(t, TOK_MUL);
            result *= parse_unary(t);
        } else if (op == TOK_DIV) {
            expect_token(t, TOK_DIV);
            long long divisor = parse_unary(t);
            if (divisor == 0) {
                return -1; // div0 error
            }
            result /= divisor;
        } else if (op == TOK_MOD) {
            expect_token(t, TOK_MOD);
            long long divisor = parse_unary(t);
            if (divisor == 0) {
                return -1; // div0 error
            }
            result %= divisor;
        } else {
            break;
        }
    }
    return result;
}

static long long parse_unary(Tokenizer *t) {
    if (match_token(t, TOK_MINUS)) {
        return -parse_unary(t);
    }
    return parse_atom(t);
}

static long long parse_atom(Tokenizer *t) {
    if (match_token(t, TOK_LPAREN)) {
        long long result = parse_expr(t);
        if (!expect_token(t, TOK_RPAREN)) {
            return -2; // parse error
        }
        return result;
    }
    Token tok = next_token(t);
    if (tok.type != TOK_NUMBER) {
        return -2; // parse error
    }
    return tok.value;
}

static bool is_valid_expr(Tokenizer *t) {
    Tokenizer saved = *t;
    long long result = parse_expr(t);
    bool valid = (peek_token(t).type == TOK_EOF);
    *t = saved;
    return valid;
}

static void parse_and_evaluate(const char *line) {
    Tokenizer t;
    tokenizer_init(&t, line);

    if (!is_valid_expr(&t)) {
        printf("ERR parse\n");
        return;
    }

    tokenizer_init(&t, line);
    long long result = parse_expr(&t);

    if (result == -1) {
        printf("ERR div0\n");
    } else if (result == -2) {
        printf("ERR parse\n");
    } else {
        printf("%lld\n", result);
    }
}

int main() {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;

    while ((read = getline(&line, &len, stdin)) != -1) {
        // Remove trailing newline
        if (read > 0 && line[read - 1] == '\n') {
            line[read - 1] = '\0';
        }

        // Skip empty lines
        if (line[0] == '\0') {
            continue;
        }

        parse_and_evaluate(line);
    }

    free(line);
    return 0;
}
