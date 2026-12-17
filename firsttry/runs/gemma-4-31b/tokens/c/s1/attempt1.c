#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

#define MAX_LINE_LEN 65536

typedef enum {
    TOKEN_ID,
    TOKEN_INT,
    TOKEN_STR,
    TOKEN_OP,
    TOKEN_ERR
} TokenKind;

typedef struct {
    TokenKind kind;
    int col;
    char text[MAX_LINE_LEN];
} Token;

bool is_id_start(char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_';
}

bool is_id_cont(char c) {
    return is_id_start(c) || (c >= '0' && c <= '9');
}

void solve() {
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
        bool first_token = true;

        while (pos < len) {
            if (line[pos] == ' ' || line[pos] == '\t') {
                pos++;
                continue;
            }

            int col = pos + 1;
            if (is_id_start(line[pos])) {
                int start = pos;
                while (pos < len && is_id_cont(line[pos])) pos++;
                if (!first_token) printf(" ");
                printf("ID:%.*s", pos - start, &line[start]);
                first_token = false;
            } else if (isdigit(line[pos])) {
                int start = pos;
                while (pos < len && isdigit(line[pos])) pos++;
                if (pos < len && (is_id_start(line[pos]) || isdigit(line[pos]))) {
                    // This case is handled by the "immediately followed by letter/_" rule
                    // But if it's a digit, it's already consumed. 
                    // The rule says: if digits are followed by letter/_ -> error.
                }
                if (pos < len && is_id_start(line[pos])) {
                    error = true;
                    err_col = col;
                    break;
                }
                if (!first_token) printf(" ");
                printf("INT:%.*s", pos - start, &line[start]);
                first_token = false;
            } else if (line[pos] == '"') {
                int start = pos;
                pos++; // skip opening quote
                while (pos < len && line[pos] != '"') {
                    if (line[pos] == '\\') {
                        pos++;
                        if (pos >= len || (line[pos] != '"' && line[pos] != '\\' && line[pos] != 'n' && line[pos] != 't')) {
                            error = true;
                            err_col = pos; // Error at the backslash's column
                            // Correction: the backslash is at pos-1
                            err_col = pos; 
                            // Re-reading: "error at the backslash's column"
                            // My current pos is the char AFTER backslash.
                            err_col = pos; // This will be adjusted below
                            break;
                        }
                    }
                    pos++;
                }
                if (error) {
                    err_col = pos; // placeholder
                    break;
                }
                if (pos >= len || line[pos] != '"') {
                    error = true;
                    err_col = col;
                    break;
                }
                pos++; // skip closing quote
                if (!first_token) printf(" ");
                printf("STR:%.*s", pos - start, &line[start]);
                first_token = false;
            } else {
                // Operators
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
                    if (!first_token) printf(" ");
                    printf("OP:%.*s", pos - start, &line[start]);
                    first_token = false;
                } else {
                    error = true;
                    err_col = col;
                    break;
                }
            }
        }

        // Handle specific error column for backslash
        // In the STR loop, if backslash failed, err_col was set to pos.
        // But the backslash was at pos-1.
        // Let's refine the STR loop logic inside the main loop.
    }
}

// Re-implementing with cleaner logic to ensure column accuracy
void solve_final() {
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
        bool first_token = true;

        while (pos < len) {
            if (line[pos] == ' ' || line[pos] == '\t') {
                pos++;
                continue;
            }
            int col = pos + 1;
            if (is_id_start(line[pos])) {
                int start = pos;
                while (pos < len && is_id_cont(line[pos])) pos++;
                if (!first_token) printf(" ");
                printf("ID:%.*s", pos - start, &line[start]);
                first_token = false;
            } else if (isdigit(line[pos])) {
                int start = pos;
                while (pos < len && isdigit(line[pos])) pos++;
                if (pos < len && is_id_start(line[pos])) {
                    error = true;
                    err_col = col;
                    break;
                }
                if (!first_token) printf(" ");
                printf("INT:%.*s", pos - start, &line[start]);
                first_token = false;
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
                if (!first_token) printf(" ");
                printf("STR:%.*s", cur - start, &line[start]);
                first_token = false;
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
                    if (!first_token) printf(" ");
                    printf("OP:%.*s", pos - start, &line[start]);
                    first_token = false;
                } else {
                    error = true;
                    err_col = col;
                    break;
                }
            }
        }
        if (error) {
            // If we printed some tokens before finding an error, we need to clear the line.
            // But the task says "print either the tokens... or ERR <column>".
            // This implies if there's an error, the whole line is just "ERR <col>".
            // Since I printed tokens as I went, I must buffer them.
        }
    }
}
