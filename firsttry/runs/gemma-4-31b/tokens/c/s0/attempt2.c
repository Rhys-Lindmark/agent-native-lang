#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

#define MAX_LINE 65536

bool is_id_start(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_';
}

bool is_id_cont(char c) {
    return is_id_start(c) || (c >= '0' && c <= '9');
}

typedef struct {
    char kind[4];
    char text[MAX_LINE];
} Token;

int main(void) {
    char line[MAX_LINE];
    while (fgets(line, sizeof(line), stdin)) {
        int len = (int)strlen(line);
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) {
            line[--len] = '\0';
        }

        bool only_whitespace = true;
        for (int i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') {
                only_whitespace = false;
                break;
            }
        }
        if (only_whitespace) continue;

        Token tokens[MAX_LINE / 2];
        int token_count = 0;
        int pos = 0;
        bool error = false;
        int err_col = 0;

        while (pos < len) {
            if (line[pos] == ' ' || line[pos] == '\t') {
                pos++;
                continue;
            }

            int col = pos + 1;
            if (is_id_start(line[pos])) {
                int start = pos;
                while (pos < len && is_id_cont(line[pos])) pos++;
                strcpy(tokens[token_count].kind, "ID");
                int tlen = pos - start;
                strncpy(tokens[token_count].text, &line[start], tlen);
                tokens[token_count].text[tlen] = '\0';
                token_count++;
            } else if (isdigit((unsigned char)line[pos])) {
                int start = pos;
                while (pos < len && isdigit((unsigned char)line[pos])) pos++;
                if (pos < len && is_id_start(line[pos])) {
                    error = true;
                    err_col = col;
                    break;
                }
                strcpy(tokens[token_count].kind, "INT");
                int tlen = pos - start;
                strncpy(tokens[token_count].text, &line[start], tlen);
                tokens[token_count].text[tlen] = '\0';
                token_count++;
            } else if (line[pos] == '"') {
                int start = pos;
                int current = pos + 1;
                while (current < len && line[current] != '"') {
                    if (line[current] == '\\') {
                        if (current + 1 >= len) break;
                        char next = line[current + 1];
                        if (next == '"' || next == '\\' || next == 'n' || next == 't') {
                            current += 2;
                            continue;
                        } else {
                            error = true;
                            err_col = current + 1;
                            break;
                        }
                    }
                    current++;
                }
                if (error) break;
                if (current >= len || line[current] != '"') {
                    error = true;
                    err_col = col;
                } else {
                    current++;
                    strcpy(tokens[token_count].kind, "STR");
                    int tlen = current - start;
                    strncpy(tokens[token_count].text, &line[start], tlen);
                    tokens[token_count].text[tlen] = '\0';
                    token_count++;
                    pos = current;
                }
                if (error) break;
            } else {
                const char *ops2[] = {"==", "!=", "<=", ">=", "&&", "||"};
                const char *ops1 = "+-*/<>=!(){};";
                bool matched = false;
                if (pos + 1 < len) {
                    for (int i = 0; i < 6; i++) {
                        if (line[pos] == ops2[i][0] && line[pos + 1] == ops2[i][1]) {
                            strcpy(tokens[token_count].kind, "OP");
                            strncpy(tokens[token_count].text, &line[pos], 2);
                            tokens[token_count].text[2] = '\0';
                            token_count++;
                            pos += 2;
                            matched = true;
                            break;
                        }
                    }
                }
                if (!matched) {
                    for (int i = 0; ops1[i]; i++) {
                        if (line[pos] == ops1[i]) {
                            strcpy(tokens[token_count].kind, "OP");
                            tokens[token_count].text[0] = line[pos];
                            tokens[token_count].text[1] = '\0';
                            token_count++;
                            pos++;
                            matched = true;
                            break;
                        }
                    }
                }
                if (!matched) {
                    error = true;
                    err_col = col;
                    break;
                }
            }
        }

        if (error) {
            printf("ERR %d\n", err_col);
        } else {
            for (int i = 0; i < token_count; i++) {
                printf("%s:%s%s", tokens[i].kind, tokens[i].text, (i == token_count - 1) ? "" : " ");
            }
            if (token_count > 0) printf("\n");
        }
    }
    return 0;
}

