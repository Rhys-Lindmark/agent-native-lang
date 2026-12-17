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

typedef enum {
    PARSE_SUCCESS,
    PARSE_ERROR,
    DIV0_ERROR
} ParseResultType;

typedef struct {
    ParseResultType type;
    long long value;
} ParseResult;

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

static ParseResult parse_expr(Tokenizer *t);

static ParseResult parse_term(Tokenizer *t) {
    ParseResult result = parse_expr(t);
    while (true) {
        TokenType op = peek_token(t).type;
        if (op == TOK_MUL) {
            expect_token(t, TOK_MUL);
            ParseResult right = parse_expr(t);
            if (right.type != PARSE_SUCCESS) return right;
            result.value *= right.value;
        } else if (op == TOK_DIV) {
            expect_token(t, TOK_DIV);
            ParseResult right = parse_expr(t);
            if (right.type != PARSE_SUCCESS) return right;
            if (right.value == 0) return (ParseResult){DIV0_ERROR, 0};
            result.value /= right.value;
        } else if (op == TOK_MOD) {
            expect_token(t, TOK_MOD);
            ParseResult right = parse_expr(t);
            if (right.type != PARSE_SUCCESS) return right;
            if (right.value == 0) return (ParseResult){DIV0_ERROR, 0};
            result.value %= right.value;
        } else {
            break;
        }
    }
    return result;
}

static ParseResult parse_expr(Tokenizer *t) {
    ParseResult result = parse_term(t);
    while (true) {
        TokenType op = peek_token(t).type;
        if (op == TOK_PLUS) {
            expect_token(t, TOK_PLUS);
            ParseResult right = parse_term(t);
            if (right.type != PARSE_SUCCESS) return right;
            result.value += right.value;
        } else if (op == TOK_MINUS) {
            expect_token(t, TOK_MINUS);
            ParseResult right = parse_term(t);
            if (right.type != PARSE_SUCCESS) return right;
            result.value -= right.value;
        } else {
            break;
        }
    }
    return result;
}

static ParseResult parse_unary(Tokenizer *t) {
    if (match_token(t, TOK_MINUS)) {
        ParseResult right = parse_unary(t);
        if (right.type != PARSE_SUCCESS) return right;
        right.value = -right.value;
        return right;
    }
    return parse_atom(t);
}

static ParseResult parse_atom(Tokenizer *t) {
    if (match_token(t, TOK_LPAREN)) {
        ParseResult result = parse_expr(t);
        if (result.type != PARSE_SUCCESS) return result;
        if (!expect_token(t, TOK_RPAREN)) {
            return (ParseResult){PARSE_ERROR, 0};
        }
        return result;
    }
    Token tok = next_token(t);
    if (tok.type != TOK_NUMBER) {
        return (ParseResult){PARSE_ERROR, 0};
    }
    return (ParseResult){PARSE_SUCCESS, tok.value};
}

static bool is_valid_expr(Tokenizer *t) {
    Tokenizer saved = *t;
    ParseResult result = parse_expr(t);
    bool valid = (peek_token(t).type == TOK_EOF);
    *t = saved;
    return valid && result.type == PARSE_SUCCESS;
}

static void parse_and_evaluate(const char *line) {
    Tokenizer t;
    tokenizer_init(&t, line);

    if (!is_valid_expr(&t)) {
        printf("ERR parse\n");
        return;
    }

    tokenizer_init(&t, line);
    ParseResult result = parse_expr(&t);

    if (result.type == DIV0_ERROR) {
        printf("ERR div0\n");
    } else if (result.type == PARSE_ERROR) {
        printf("ERR parse\n");
    } else {
        printf("%lld\n", result.value);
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
