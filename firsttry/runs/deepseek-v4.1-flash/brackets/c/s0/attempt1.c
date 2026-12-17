#include <stdio.h>
#include <string.h>
#include <stdlib.h>

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        /* strip trailing newline / CR */
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r'))
            line[--len] = '\0';

        if (len == 0)
            continue;

        /* stack of opener columns and characters */
        int *col = malloc((size_t)len * sizeof(int));
        char *st = malloc((size_t)len);
        if (!col || !st) {
            free(col); free(st); free(line);
            return 0;
        }
        int top = 0;
        int maxdepth = 0;
        int errcol = 0;
        int ok = 1;

        for (ssize_t i = 0; i < len; i++) {
            char ch = line[i];
            char close = 0;
            if (ch == '(' || ch == '[' || ch == '{' || ch == '<') {
                st[top] = ch;
                col[top] = (int)(i + 1);
                top++;
                if (top > maxdepth) maxdepth = top;
            } else if (ch == ')' || ch == ']' || ch == '}' || ch == '>') {
                if (ch == ')') close = '(';
                else if (ch == ']') close = '[';
                else if (ch == '}') close = '{';
                else close = '<';

                if (top == 0 || st[top - 1] != close) {
                    errcol = (int)(i + 1);
                    ok = 0;
                    break;
                }
                top--;
            }
        }

        if (ok && top > 0) {
            errcol = col[top - 1];
            ok = 0;
        }

        if (ok)
            printf("OK %d\n", maxdepth);
        else
            printf("ERR %d\n", errcol);

        free(col);
        free(st);
    }

    free(line);
    return 0;
}
