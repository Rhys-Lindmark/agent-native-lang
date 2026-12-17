#include <stdio.h>
#include <string.h>
#include <ctype.h>

#define MAXL 100000

static int is_alpha_(int c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_';
}
static int is_digit(int c) { return c >= '0' && c <= '9'; }

int main(void) {
    static char line[MAXL + 2];
    while (fgets(line, sizeof line, stdin)) {
        size_t len = strlen(line);
        /* strip trailing newline / CR */
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        /* skip empty or whitespace-only lines */
        int only_ws = 1;
        for (size_t i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') { only_ws = 0; break; }
        }
        if (only_ws) continue;

        char out[MAXL * 4];
        size_t outlen = 0;
        int err_col = -1;
        size_t i = 0;
        int first_tok = 1;

        while (i < len) {
            char c = line[i];
            if (c == ' ' || c == '\t') { i++; continue; }

            size_t col = i + 1; /* 1-based */
            size_t start = i;
            const char *kind = NULL;
            size_t tokend = 0;

            if (is_alpha_((unsigned char)c)) {
                size_t j = i + 1;
                while (j < len && (is_alpha_((unsigned char)line[j]) || is_digit((unsigned char)line[j]))) j++;
                kind = "ID";
                tokend = j;
            } else if (is_digit((unsigned char)c)) {
                size_t j = i + 1;
                while (j < len && is_digit((unsigned char)line[j])) j++;
                if (j < len && is_alpha_((unsigned char)line[j])) {
                    err_col = (int)col;
                    break;
                }
                kind = "INT";
                tokend = j;
            } else if (c == '"') {
                size_t j = i + 1;
                int bad = 0;
                int missing = 0;
                while (1) {
                    if (j >= len) { missing = 1; break; }
                    char d = line[j];
                    if (d == '"') { j++; break; }
                    if (d == '\\') {
                        if (j + 1 >= len) { missing = 1; break; }
                        char e = line[j+1];
                        if (e == '"' || e == '\\' || e == 'n' || e == 't') {
                            j += 2;
                        } else {
                            bad = 1;
                            /* error at backslash column: j+1 1-based */
                            err_col = (int)(j + 1);
                            break;
                        }
                    } else {
                        j++;
                    }
                }
                if (bad) break;
                if (missing) { err_col = (int)col; break; }
                kind = "STR";
                tokend = j;
            } else {
                /* OP: longest match among multi-char, then singles */
                static const char *multi[] = {"==", "!=", "<=", ">=", "&&", "||"};
                const char *op = NULL;
                for (int m = 0; m < 6; m++) {
                    size_t ml = 2;
                    if (i + ml <= len && strncmp(line + i, multi[m], ml) == 0) {
                        op = multi[m];
                        break;
                    }
                }
                if (op) {
                    kind = "OP";
                    tokend = i + 2;
                } else {
                    static const char singles[] = "+-*/<>=!(){};";
                    if (strchr(singles, c)) {
                        kind = "OP";
                        tokend = i + 1;
                    } else {
                        err_col = (int)col;
                        break;
                    }
                }
            }

            if (err_col >= 0) break;

            /* append token */
            if (!first_tok) { out[outlen++] = ' '; }
            first_tok = 0;
            size_t kl = strlen(kind);
            memcpy(out + outlen, kind, kl); outlen += kl;
            out[outlen++] = ':';
            size_t tl = tokend - start;
            memcpy(out + outlen, line + start, tl); outlen += tl;

            i = tokend;
        }

        if (err_col >= 0) {
            printf("ERR %d\n", err_col);
        } else {
            out[outlen] = '\0';
            printf("%s\n", out);
        }
    }
    return 0;
}
