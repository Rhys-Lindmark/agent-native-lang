#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

typedef long long value_t;

typedef struct {
    const char *s;
    size_t pos;
    size_t len;
} Parser;

typedef enum {
    TOK_INT,
    TOK_PLUS,
    TOK_MINUS,
    TOK_MUL,
    TOK_DIV,
    TOK_MOD,
    TOK_LPAREN,
    TOK_RPAREN,
    TOK_EOF,
    TOK_ERR
} TokenType;

typedef struct {
    TokenType type;
    value_t num;
} Token;

static Token peek(Parser *p);

static Token next(Parser *p) {
    Token t = peek(p);
    if (t.type == TOK_INT) {
        size_t start = p->pos;
        while (p->pos < p->len && isdigit(p->s[p->pos])) p->pos++;
    } else {
        p->pos += 1;
    }
    return t;
}

static Token peek(Parser *p) {
    if (p->pos >= p->len) {
        return (Token){TOK_EOF, 0};
    }
    char c = p->s[p->pos];
    if (isspace(c)) {
        size_t start = p->pos;
        while (p->pos < p->len && isspace(p->s[p->pos])) p->pos++;
        return peek(p); // skip spaces
    }
    if (c == '+') {
        return (Token){TOK_PLUS, 0};
    } else if (c == '-') {
        return (Token){TOK_MINUS, 0};
    } else if (c == '*') {
        return (Token){TOK_MUL, 0};
    } else if (c == '/') {
        return (Token){TOK_DIV, 0};
    } else if (c == '%') {
        return (Token){TOK_MOD, 0};
    } else if (c == '(') {
        return (Token){TOK_LPAREN, 0};
    } else if (c == ')') {
        return (Token){TOK_RPAREN, 0};
    } else if (isdigit(c)) {
        size_t start = p->pos;
        while (p->pos < p->len && isdigit(p->s[p->pos])) p->pos++;
        char *end;
        value_t n = strtoll(p->s + start, &end, 10);
        if (end != p->s + p->pos) {
            return (Token){TOK_ERR, 0}; // invalid number
        }
        return (Token){TOK_INT, n};
    } else {
        return (Token){TOK_ERR, 0};
    }
}

static void error(const char *msg) {
    printf("%s\n", msg);
    exit(0);
}

static value_t expr(Parser *p);

static value_t unary(Parser *p) {
    Token t = peek(p);
    if (t.type == TOK_MINUS) {
        next(p);
        return -unary(p);
    } else if (t.type == TOK_LPAREN) {
        next(p);
        value_t v = expr(p);
        t = next(p);
        if (t.type != TOK_RPAREN) {
            error("ERR parse");
        }
        return v;
    } else if (t.type == TOK_INT) {
        return next(p).num;
    } else {
        error("ERR parse");
        return 0; // unreachable
    }
}

static value_t term(Parser *p) {
    value_t l = unary(p);
    while (true) {
        Token t = peek(p);
        if (t.type == TOK_MUL) {
            next(p);
            value_t r = unary(p);
            if (r == 0) error("ERR div0");
            l *= r;
        } else if (t.type == TOK_DIV) {
            next(p);
            value_t r = unary(p);
            if (r == 0) error("ERR div0");
            l /= r;
        } else if (t.type == TOK_MOD) {
            next(p);
            value_t r = unary(p);
            if (r == 0) error("ERR div0");
            l %= r;
        } else {
            break;
        }
    }
    return l;
}

static value_t expr(Parser *p) {
    value_t l = term(p);
    while (true) {
        Token t = peek(p);
        if (t.type == TOK_PLUS) {
            next(p);
            l += term(p);
        } else if (t.type == TOK_MINUS) {
            next(p);
            l -= term(p);
        } else {
            break;
        }
    }
    return l;
}

static void process_line(const char *line, size_t len) {
    if (len == 0 || (len == 1 && line[0] == '\n')) return;
    Parser p = {line, 0, len};
    while (peek(&p).type == TOK_EOF && p.pos < p.len && isspace(line[p.pos])) p.pos++;
    if (peek(&p).type == TOK_EOF) return;
    value_t result = expr(&p);
    if (peek(&p).type != TOK_EOF) {
        error("ERR parse");
    }
    printf("%lld\n", result);
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;
    while ((len = getline(&line, &cap, stdin)) != -1) {
        process_line(line, (size_t)len);
    }
    free(line);
    return 0;
}
