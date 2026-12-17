#include <stdio.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    char type;
    int col;
} Bracket;

#define MAX_DEPTH 1000

int main(void) {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        int col = 0;
        int depth = 0;
        int max_depth = 0;
        Bracket stack[MAX_DEPTH];
        int stack_top = -1;
        bool error = false;
        bool has_brackets = false;

        // Process each character in the line
        for (col = 0; line[col] != '\0' && line[col] != '\n'; col++) {
            char c = line[col];
            if (c == '(' || c == '[' || c == '{' || c == '<') {
                has_brackets = true;
                // Push to stack
                if (stack_top < MAX_DEPTH - 1) {
                    stack[++stack_top].type = c;
                    stack[stack_top].col = col;
                    depth++;
                    if (depth > max_depth) {
                        max_depth = depth;
                    }
                } else {
                    // Stack overflow, treat as error
                    error = true;
                    printf("ERR %d\n", col + 1);
                    break;
                }
            } else if (c == ')' || c == ']' || c == '}' || c == '>') {
                has_brackets = true;
                if (stack_top >= 0) {
                    char top = stack[stack_top].type;
                    if ((top == '(' && c == ')') ||
                        (top == '[' && c == ']') ||
                        (top == '{' && c == '}') ||
                        (top == '<' && c == '>')) {
                        // Matching pair, pop from stack
                        stack_top--;
                        depth--;
                    } else {
                        // Mismatched closing bracket
                        error = true;
                        printf("ERR %d\n", col + 1);
                        break;
                    }
                } else {
                    // Closing bracket with no matching opener
                    error = true;
                    printf("ERR %d\n", col + 1);
                    break;
                }
            }
        }

        if (!error && !has_brackets) {
            // Skip empty lines
            continue;
        }

        if (!error && stack_top >= 0) {
            // Unmatched opening brackets remain
            error = true;
            printf("ERR %d\n", stack[stack_top].col + 1);
        }

        if (!error) {
            printf("OK %d\n", max_depth);
        }
    }
    return 0;
}
