#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

static int is_id_start(int c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_';
}
static int is_id_char(int c) {
    return is_id_start(c) || (c >= '0' && c <= '9');
}
static int is_digit(int c) {
    return c >= '0' && c <= '9';
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        /* strip trailing newline / CR */
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }

        /* check if line is empty or only spaces/tabs */
        int only_ws = 1;
        for (ssize_t i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') { only_ws = 0; break; }
        }
        if (only_ws) continue;

        /* tokenize */
        char out[8192];
        size_t outlen = 0;
        int first_token = 1;
        int error = 0;
        long err_col = 0;

        ssize_t i = 0;
        while (i < len) {
            char c = line[i];
            if (c == ' ' || c == '\t') { i++; continue; }

            long col = (long)i + 1;

            if (is_id_start((unsigned char)c)) {
                ssize_t start = i;
                i++;
                while (i < len && is_id_char((unsigned char)line[i])) i++;
                if (!first_token) out[outlen++] = ' ';
                first_token = 0;
                outlen += (size_t)snprintf(out + outlen, sizeof(out) - outlen, "ID:%.*s", (int)(i - start), line + start);
                continue;
            }

            if (is_digit((unsigned char)c)) {
                ssize_t start = i;
                i++;
                while (i < len && is_digit((unsigned char)line[i])) i++;
                if (i < len && is_id_start((unsigned char)line[i])) {
                    error = 1;
                    err_col = col;
                    break;
                }
                if (!first_token) out[outlen++] = ' ';
                first_token = 0;
                outlen += (size_t)snprintf(out + outlen, sizeof(out) - outlen, "INT:%.*s", (int)(i - start), line + start);
                continue;
            }

            if (c == '"') {
                ssize_t start = i;
                i++;
                int closed = 0;
                int bad = 0;
                long bad_col = 0;
                while (i < len) {
                    char d = line[i];
                    if (d == '\\') {
                        if (i + 1 >= len) {
                            /* backslash then end of line: missing closing quote? 
                               Actually backslash at end without valid escape -> error at backslash */
                            bad = 1;
                            bad_col = (long)i + 1;
                            break;
                        }
                        char e = line[i+1];
                        if (e == '"' || e == '\\' || e == 'n' || e == 't') {
                            i += 2;
                        } else {
                            bad = 1;
                            bad_col = (long)i + 1;
                            break;
                        }
                    } else if (d == '"') {
                        i++;
                        closed = 1;
                        break;
                    } else {
                        i++;
                    }
                }
                if (bad) {
                    error = 1;
                    err_col = bad_col;
                    break;
                }
                if (!closed) {
                    error = 1;
                    err_col = col;
                    break;
                }
                if (!first_token) out[outlen++] = ' ';
                first_token = 0;
                outlen += (size_t)snprintf(out + outlen, sizeof(out) - outlen, "STR:%.*s", (int)(i - start), line + start);
                continue;
            }

            /* operators */
            {
                const char *op = NULL;
                int oplen = 0;
                if (i + 1 < len) {
                    char c2 = line[i+1];
                    if ((c == '=' && c2 == '=') ||
                        (c == '!' && c2 == '=') ||
                        (c == '<' && c2 == '=') ||
                        (c == '>' && c2 == '=') ||
                        (c == '&' && c2 == '&') ||
                        (c == '|' && c2 == '|')) {
                        oplen = 2;
                    }
                }
                if (oplen == 0) {
                    if (c == '+' || c == '-' || c == '*' || c == '/' ||
                        c == '<' || c == '>' || c == '=' || c == '!' ||
                        c == '(' || c == ')' || c == '{' || c == '}' || c == ';') {
                        oplen = 1;
                    }
                }
                if (oplen == 0) {
                    error = 1;
                    err_col = col;
                    break;
                }
                if (!first_token) out[outlen++] = ' ';
                first_token = 0;
                outlen += (size_t)snprintf(out + outlen, sizeof(out) - outlen, "OP:%.*s", oplen, line + i);
                i += oplen;
                continue;
            }
        }

        if (error) {
            printf("ERR %ld\n", err_col);
        } else {
            out[outlen] = '\0';
            printf("%s\n", out);
        }
    }

    free(line);
    return 0;
}
