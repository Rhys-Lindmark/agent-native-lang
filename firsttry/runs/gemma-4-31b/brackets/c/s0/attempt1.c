#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_LINE_LENGTH 65536

typedef struct {
    char type;
    int col;
} Bracket;

int main(void) {
    char line[MAX_LINE_LENGTH];
    Bracket stack[MAX_LINE_LENGTH];

    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline characters
        line[strcspn(line, "\r\n")] = 0;

        // Skip completely empty lines
        if (line[0] == '\0') {
            continue;
        }

        int stack_ptr = 0;
        int max_depth = 0;
        int error_col = -1;

        for (int i = 0; line[i] != '\0'; i++) {
            char c = line[i];
            int col = i + 1;

            if (c == '(' || c == '[' || c == '{' || c == '<') {
                stack[stack_ptr].type = c;
                stack[stack_ptr].col = col;
                stack_ptr++;
                if (stack_ptr > max_depth) {
                    max_depth = stack_ptr;
                }
            } else if (c == ')' || c == ']' || c == '}' || c == '>') {
                char opener = 0;
                if (c == ')') opener = '(';
                else if (c == ']') opener = '[';
                else if (c == '}') opener = '{';
                else if (c == '>') opener = '<';

                if (stack_ptr == 0 || stack[stack_ptr - 1].type != opener) {
                    error_col = col;
                    break;
                } else {
                    stack_ptr--;
                }
            }
        }

        if (error_col != -1) {
            printf("ERR %d\n", error_col);
        } else if (stack_ptr > 0) {
            // Unclosed openers: use the column of the most recent one
            printf("ERR %d\n", stack[stack_ptr - 1].col);
        } else {
            printf("OK %d\n", max_depth);
        }
    }

    return 0;
}

