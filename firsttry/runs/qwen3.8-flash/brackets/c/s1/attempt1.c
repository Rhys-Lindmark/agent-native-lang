#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *line = NULL;
    size_t len = 0;
    ssize_t nread;

    while ((nread = getline(&line, &len, stdin)) != -1) {
        /* Skip completely empty lines */
        if (nread == 0 || (nread == 1 && line[0] == '\n')) {
            continue;
        }

        /* Remove trailing newline for processing */
        if (nread > 0 && line[nread - 1] == '\n') {
            line[nread - 1] = '\0';
            nread--;
        }

        /* Stack to track open brackets: store column and type */
        int stack_col[4096];
        char stack_type[4096];
        int top = 0;
        int max_depth = 0;
        int err_col = 0;
        int ok = 1;

        for (ssize_t i = 0; i < nread; i++) {
            char c = line[i];
            int col = (int)(i + 1); /* 1-based column */

            if (c == '(' || c == '[' || c == '{' || c == '<') {
                stack_col[top] = col;
                stack_type[top] = c;
                top++;
                if (top > max_depth) {
                    max_depth = top;
                }
            } else if (c == ')' || c == ']' || c == '}' || c == '>') {
                char expected_open;
                switch (c) {
                    case ')': expected_open = '('; break;
                    case ']': expected_open = '['; break;
                    case '}': expected_open = '{'; break;
                    case '>': expected_open = '<'; break;
                    default: expected_open = 0; break;
                }

                if (top == 0) {
                    /* No matching opener */
                    err_col = col;
                    ok = 0;
                    break;
                }

                top--;
                if (stack_type[top] != expected_open) {
                    /* Mismatched bracket */
                    err_col = col;
                    ok = 0;
                    break;
                }
            }
        }

        if (ok && top > 0) {
            /* Unclosed brackets remain; report the most recently opened one still unclosed */
            /* The most recent unclosed opener is at index top-1 in our stack */
            err_col = stack_col[top - 1];
            ok = 0;
        }

        if (ok) {
            printf("OK %d\n", max_depth);
        } else {
            printf("ERR %d\n", err_col);
        }
    }

    free(line);
    return 0;
}
