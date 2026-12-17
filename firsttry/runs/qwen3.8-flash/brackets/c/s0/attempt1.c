#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char matching_opener(char closer) {
    switch (closer) {
        case ')': return '(';
        case ']': return '[';
        case '}': return '{';
        case '>': return '<';
        default: return 0;
    }
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;
    
    while ((len = getline(&line, &cap, stdin)) != -1) {
        /* Skip completely empty lines */
        if (len == 0 || (len == 1 && line[0] == '\n')) {
            continue;
        }
        
        /* Remove trailing newline if present */
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        
        /* Stack for openers and their columns */
        struct {
            char ch;
            int col;
        } stack[4096];
        int top = 0;
        int max_depth = 0;
        int err_col = 0;
        int error = 0;
        
        for (int i = 0; i < len; i++) {
            char c = line[i];
            int col = i + 1; /* 1-based column */
            
            if (c == '(' || c == '[' || c == '{' || c == '<') {
                stack[top].ch = c;
                stack[top].col = col;
                top++;
                if (top > max_depth) max_depth = top;
            } else if (c == ')' || c == ']' || c == '}' || c == '>') {
                char expected = matching_opener(c);
                if (top == 0 || stack[top-1].ch != expected) {
                    err_col = col;
                    error = 1;
                    break;
                } else {
                    top--;
                }
            }
        }
        
        if (!error && top > 0) {
            /* Most recently opened unclosed bracket is at stack[top-1] */
            err_col = stack[top-1].col;
            error = 1;
        }
        
        if (error) {
            printf("ERR %d\n", err_col);
        } else {
            printf("OK %d\n", max_depth);
        }
    }
    
    free(line);
    return 0;
}
