#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    char open;
    char close;
} BracketPair;

static const BracketPair pairs[] = {
    {'(', ')'},
    {'[', ']'},
    {'{', '}'},
    {'<', '>'}
};

static int find_matching_open(char close) {
    for (size_t i = 0; i < sizeof(pairs)/sizeof(pairs[0]); i++) {
        if (pairs[i].close == close) {
            return pairs[i].open;
        }
    }
    return -1;
}

static bool is_opener(char c) {
    for (size_t i = 0; i < sizeof(pairs)/sizeof(pairs[0]); i++) {
        if (pairs[i].open == c) {
            return true;
        }
    }
    return false;
}

static bool is_closer(char c) {
    for (size_t i = 0; i < sizeof(pairs)/sizeof(pairs[0]); i++) {
        if (pairs[i].close == c) {
            return true;
        }
    }
    return false;
}

int main(void) {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;

    while ((read = getline(&line, &len, stdin)) != -1) {
        if (read == 1 && line[0] == '\n') {  // Empty line
            continue;
        }

        int depth = 0;
        int max_depth = 0;
        int error_col = -1;
        char stack[1024];  // Safe assumption for reasonable line lengths
        size_t stack_size = 0;

        for (size_t i = 0; i < (size_t)read - 1; i++) {  // -1 to exclude newline
            char c = line[i];

            if (is_opener(c)) {
                stack[stack_size++] = c;
                depth++;
                if (depth > max_depth) {
                    max_depth = depth;
                }
            } else if (is_closer(c)) {
                if (stack_size == 0) {
                    error_col = (int)i + 1;  // 1-based column
                    break;
                }

                char last_open = stack[--stack_size];
                depth--;

                if (last_open != find_matching_open(c)) {
                    error_col = (int)i + 1;
                    break;
                }
            }
        }

        if (error_col != -1) {
            printf("ERR %d\n", error_col);
        } else if (stack_size > 0) {
            // Find the column of the last unclosed opener
            error_col = 0;
            depth = 0;
            for (size_t i = 0; i < (size_t)read - 1; i++) {
                char c = line[i];
                if (is_opener(c)) {
                    depth++;
                    if (depth == (int)stack_size) {
                        error_col = (int)i + 1;
                        break;
                    }
                } else if (is_closer(c)) {
                    depth--;
                }
            }
            printf("ERR %d\n", error_col);
        } else {
            printf("OK %d\n", max_depth);
        }
    }

    free(line);
    return 0;
}
