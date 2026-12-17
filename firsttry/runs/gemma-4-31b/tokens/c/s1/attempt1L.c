#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <stdlib.h>

#define MAX_LINE_LEN 65536

typedef struct {
    char *kind;
    char *text;
} TokenBuf;

bool is_id_start(char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_';
}

bool is_id_cont(char c) {
    return is_id_start(c) || (c >= '0' && c <= '9');
}

int main() {
    char line[MAX_LINE_LEN];
    while (fgets(line, sizeof(line), stdin)) {
        int len = strlen(line);
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) {
            line[--len] = '\0';
        }
        bool only_ws = true;
        for (int i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') {
                only_ws = false;
                break;
            }
        }
        if (only_ws) continue;

        int pos = 0;
        bool error = false;
        int err_col = 0;
        
        TokenBuf tokens[1024];
        int token_count = 0;

        while (pos < len) {
            if (line[pos] == ' ' || line[pos] == '\t') {
                pos++;
                continue;
            }
            int col = pos + 1;
            if (is_id_start(line[pos])) {
                int start = pos;
                while (pos < len && is_id_cont(line[pos])) pos++;
                tokens[token_count].kind = "ID";
                tokens[token_count].text = strndup(&line[start], pos - start);
                token_count++;
            } else if (isdigit(line[pos])) {
                int start = pos;
                while (pos < len && isdigit(line[pos])) pos++;
                if (pos < len && is_id_start(line[pos])) {
                    error = true;
                    err_col = col;
                    break;
                }
                tokens[token_count].kind = "INT";
                tokens[token_count].text = strndup(&line[start], pos - start);
                token_count++;
            } else if (line[pos] == '"') {
                int start = pos;
                int cur = pos + 1;
                bool str_err = false;
                int str_err_col = 0;
                while (cur < len && line[cur] != '"') {
                    if (line[cur] == '\\') {
                        if (cur + 1 >= len || (line[cur+1] != '"' && line[cur+1] != '\\' && line[cur+1] != 'n' && line[cur+1] != 't')) {
                            str_err = true;
                            str_err_col = cur + 1;
                            break;
                        }
                        cur += 2;
                    } else {
                        cur++;
                    }
                }
                if (str_err) {
                    error = true;
                    err_col = str_err_col;
                    break;
                }
                if (cur >= len || line[cur] != '"') {
                    error = true;
                    err_col = col;
                    break;
                }
                cur++;
                tokens[token_count].kind = "STR";
                tokens[token_count].text = strndup(&line[start], cur - start);
                token_count++;
                pos = cur;
            } else {
                int start = pos;
                bool found_op = false;
                const char *ops2[] = {"==", "!=", "<=", ">=", "&&", "||"};
                for (int i = 0; i < 6; i++) {
                    if (pos + 1 < len && line[pos] == ops2[i][0] && line[pos+1] == ops2[i][1]) {
                        pos += 2;
                        found_op = true;
                        break;
                    }
                }
                if (!found_op) {
                    const char *ops1 = "+-*/<>=!(){};";
                    for (int i = 0; ops1[i]; i++) {
                        if (line[pos] == ops1[i]) {
                            pos++;
                            found_op = true;
                            break;
                        }
                    }
                }
                if (found_op) {
                    tokens[token_count].kind = "OP";
                    tokens[token_count].text = strndup(&line[start], pos - start);
                    token_count++;
                } else {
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
                free(tokens[i].text);
            }
            printf("\n");
        }
        if (!error) {
            // handled by free in loop
        } else {
            for (int i = 0; i < token_count; i++) free(tokens[i].text);
        }
    }
    return 0;
}
