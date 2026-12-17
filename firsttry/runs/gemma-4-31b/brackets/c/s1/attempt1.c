#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_LINE_LENGTH 65536

typedef struct {
    char type;
    int col;
} Bracket;

int is_opening(char c) {
    return (c == '(' || c == '[' || c == '{' || c == '<');
}

int is_closing(char c) {
    return (c == ')' || c == ']' || c == '}' || c == '>');
}

char get_partner(char c) {
    if (c == ')') return '(';
    if (c == ']') return '[';
    if (c == '}') return '{';
    if (c == '>') return '<';
    return 0;
}

int main(void) {
    char *line = malloc(MAX_LINE_LENGTH);
    if (!line) return 1;

    // Stack to track opening brackets and their columns
    Bracket *stack = malloc(MAX_LINE_LENGTH * sizeof(Bracket));
    if (!stack) {
        free(line);
        return 1;
    }

    while (fgets(line, MAX_LINE_LENGTH, stdin)) {
        // Remove trailing newline characters
        size_t len = strlen(line);
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) {
            line[--len] = '\0';
        }

        // Skip completely empty lines
        if (len == 0) continue;

        int stack_ptr = 0;
        int max_depth = 0;
        int error_col = -1;

        for (int i = 0; line[i] != '\0'; i++) {
            char c = line[i];
            int col = i + 1;

            if (is_opening(c)) {
                stack[stack_ptr].type = c;
                stack[stack_ptr].col = col;
                stack_ptr++;
                if (stack_ptr > max_depth) {
                    max_depth = stack_ptr;
                }
            } else if (is_closing(c)) {
                if (stack_ptr == 0 || stack[stack_ptr - 1].type != get_partner(c)) {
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
            // If scan ends with unclosed openers, report the most recent one
            printf("ERR %d\n", stack[stack_ptr - 1].col);
        } else {
            printf("OK %d\n", max_depth);
        }
    }

    free(line);
    free(stack);
    return 0;
}
