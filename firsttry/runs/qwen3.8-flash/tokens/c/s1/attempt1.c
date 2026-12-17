#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Token kinds */
enum {
    TOK_ID,
    TOK_INT,
    TOK_STR,
    TOK_OP
};

typedef struct {
    int kind;
    char *text; /* heap-allocated, includes quotes for STR */
} Token;

static void free_tokens(Token *toks, int n) {
    for (int i = 0; i < n; i++) {
        free(toks[i].text);
    }
    free(toks);
}

/* Check if a character is valid as part of an identifier (after first char) */
static int is_id_char(int c) {
    return isalnum(c) || c == '_';
}

/* Check if a character can start an identifier */
static int is_id_start(int c) {
    return isalpha(c) || c == '_';
}

/* Try to match one of the two-character operators starting at pos.
   Returns length of matched op (2 or 1) and sets op_str to point to it,
   or returns 0 if no operator matches. */
static int match_op(const char *line, int len, int pos, const char **op_out) {
    if (pos + 1 >= len) return 0;
    char c1 = line[pos];
    char c2 = line[pos+1];
    
    /* Two-char ops: == != <= >= && || */
    if ((c1 == '=' && c2 == '=') ||
        (c1 == '!' && c2 == '=') ||
        (c1 == '<' && c2 == '=') ||
        (c1 == '>' && c2 == '=') ||
        (c1 == '&' && c2 == '&') ||
        (c1 == '|' && c2 == '|')) {
        *op_out = &line[pos];
        return 2;
    }
    
    /* Single-char ops: + - * / < > = ! ( ) { } ; */
    if (c1 == '+' || c1 == '-' || c1 == '*' || c1 == '/' ||
        c1 == '<' || c1 == '>' || c1 == '=' || c1 == '!' ||
        c1 == '(' || c1 == ')' || c1 == '{' || c1 == '}' ||
        c1 == ';') {
        *op_out = &line[pos];
        return 1;
    }
    
    return 0;
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t read_len;
    
    while ((read_len = getline(&line, &cap, stdin)) != -1) {
        /* Remove trailing newline/carriage return if present */
        while (read_len > 0 && (line[read_len-1] == '\n' || line[read_len-1] == '\r')) {
            line[--read_len] = '\0';
        }
        
        int len = (int)read_len;
        
        /* Skip empty lines or lines with only spaces/tabs */
        int all_blank = 1;
        for (int i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') {
                all_blank = 0;
                break;
            }
        }
        if (all_blank) {
            continue;
        }
        
        /* Tokenize */
        Token *tokens = NULL;
        int ntok = 0, tok_cap = 0;
        int err_col = -1; /* 1-based column of error, -1 means no error */
        
        int pos = 0;
        while (pos < len) {
            /* Skip spaces and tabs */
            if (line[pos] == ' ' || line[pos] == '\t') {
                pos++;
                continue;
            }
            
            int col = pos + 1; /* 1-based column */
            
            /* ID */
            if (is_id_start((unsigned char)line[pos])) {
                int start = pos;
                pos++;
                while (pos < len && is_id_char((unsigned char)line[pos])) {
                    pos++;
                }
                int tlen = pos - start;
                char *txt = malloc(tlen + 1);
                memcpy(txt, line + start, tlen);
                txt[tlen] = '\0';
                
                if (ntok >= tok_cap) {
                    tok_cap = tok_cap ? tok_cap * 2 : 8;
                    tokens = realloc(tokens, tok_cap * sizeof(Token));
                }
                tokens[ntok].kind = TOK_ID;
                tokens[ntok].text = txt;
                ntok++;
                continue;
            }
            
            /* INT */
            if (isdigit((unsigned char)line[pos])) {
                int start = pos;
                pos++;
                while (pos < len && isdigit((unsigned char)line[pos])) {
                    pos++;
                }
                int tlen = pos - start;
                
                /* Check if immediately followed by letter or underscore -> error at first digit's column */
                if (pos < len && (isalpha((unsigned char)line[pos]) || line[pos] == '_')) {
                    err_col = start + 1; /* 1-based column of first digit */
                    goto tokenize_done;
                }
                
                char *txt = malloc(tlen + 1);
                memcpy(txt, line + start, tlen);
                txt[tlen] = '\0';
                
                if (ntok >= tok_cap) {
                    tok_cap = tok_cap ? tok_cap * 2 : 8;
                    tokens = realloc(tokens, tok_cap * sizeof(Token));
                }
                tokens[ntok].kind = TOK_INT;
                tokens[ntok].text = txt;
                ntok++;
                continue;
            }
            
            /* STR */
            if (line[pos] == '"') {
                int start = pos;
                pos++; /* skip opening quote */
                int closed = 0;
                while (pos < len) {
                    if (line[pos] == '\\') {
                        /* Backslash escape */
                        pos++;
                        if (pos >= len) {
                            /* Missing closing quote, error at opening quote column */
                            err_col = start + 1;
                            goto tokenize_done;
                        }
                        char esc = line[pos];
                        if (esc != '"' && esc != '\\' && esc != 'n' && esc != 't') {
                            /* Invalid escape: error at backslash's column */
                            err_col = pos; /* pos is 0-based index of backslash? No, backslash was at pos-1 after increment... let me recheck */
                            /* Actually, when we entered this block, line[pos] was '\\'. Then pos++ made pos point to the char after backslash.
                               So the backslash is at index pos-1. Column is (pos-1)+1 = pos. */
                            err_col = pos; /* 1-based column of the backslash */
                            goto tokenize_done;
                        }
                        pos++; /* skip the escaped char */
                    } else if (line[pos] == '"') {
                        closed = 1;
                        pos++; /* skip closing quote */
                        break;
                    } else {
                        pos++;
                    }
                }
                
                if (!closed) {
                    /* Missing closing quote */
                    err_col = start + 1; /* 1-based column of opening quote */
                    goto tokenize_done;
                }
                
                int tlen = pos - start;
                char *txt = malloc(tlen + 1);
                memcpy(txt, line + start, tlen);
                txt[tlen] = '\0';
                
                if (ntok >= tok_cap) {
                    tok_cap = tok_cap ? tok_cap * 2 : 8;
                    tokens = realloc(tokens, tok_cap * sizeof(Token));
                }
                tokens[ntok].kind = TOK_STR;
                tokens[ntok].text = txt;
                ntok++;
                continue;
            }
            
            /* OP */
            const char *op_str;
            int op_len = match_op(line, len, pos, &op_str);
            if (op_len > 0) {
                char *txt = malloc(op_len + 1);
                memcpy(txt, op_str, op_len);
                txt[op_len] = '\0';
                
                if (ntok >= tok_cap) {
                    tok_cap = tok_cap ? tok_cap * 2 : 8;
                    tokens = realloc(tokens, tok_cap * sizeof(Token));
                }
                tokens[ntok].kind = TOK_OP;
                tokens[ntok].text = txt;
                ntok++;
                pos += op_len;
                continue;
            }
            
            /* Any other character is an error */
            err_col = col;
            goto tokenize_done;
        }
        
tokenize_done:
        if (err_col >= 0) {
            printf("ERR %d\n", err_col);
        } else {
            for (int i = 0; i < ntok; i++) {
                if (i > 0) putchar(' ');
                const char *kind_str;
                switch (tokens[i].kind) {
                    case TOK_ID:  kind_str = "ID"; break;
                    case TOK_INT: kind_str = "INT"; break;
                    case TOK_STR: kind_str = "STR"; break;
                    case TOK_OP:  kind_str = "OP"; break;
                    default:      kind_str = "?"; break;
                }
                printf("%s:%s", kind_str, tokens[i].text);
            }
            putchar('\n');
        }
        
        free_tokens(tokens, ntok);
    }
    
    free(line);
    return 0;
}
