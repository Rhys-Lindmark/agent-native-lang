#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main() {
    char width_str[32];
    if (!fgets(width_str, sizeof(width_str), stdin)) return 0;
    if (width_str[0] == '0' || !isdigit((unsigned char)width_str[0])) {
        printf("ERR\n"); return 0;
    }
    char *endptr;
    int w = (int)strtol(width_str, &endptr, 10);
    while (*endptr && *endptr != '\n' && *endptr != '\r') {
        printf("ERR\n"); return 0;
    }
    if (w < 1 || w > 200) {
        printf("ERR\n"); return 0;
    }

    int current_line_len = 0;
    int first_paragraph = 1;
    int in_paragraph = 0;
    int word_found_on_line = 0;
    char word[10000];
    int word_idx = 0;
    int c;

    while ((c = getchar()) != EOF) {
        if (c != ' ' && c != '\n' && c != '\r' && c != '\t') {
            word[word_idx++] = (char)c;
            word_found_on_line = 1;
        } else {
            if (word_idx > 0) {
                if (!first_paragraph && !in_paragraph) printf("\n");
                if (in_paragraph == 0 && !first_paragraph) { /* handled by \n above */ }
                
                // Transition to paragraph
                if (!in_paragraph) {
                    if (!first_paragraph) printf("\n");
                    in_paragraph = 1;
                    first_paragraph = 0;
                    current_line_len = 0;
                }

                word[word_idx] = '\0';
                int len = word_idx;
                int start = 0;
                while (len > w) {
                    if (current_line_len > 0) printf("\n");
                    for (int i = 0; i < w; i++) putchar(word[start + i]);
                    printf("\n");
                    start += w; len -= w; current_line_len = 0;
                }
                char *rem = word + start;
                int rem_len = len;
                if (current_line_len == 0) {
                    printf("%s", rem);
                    current_line_len = rem_len;
                } else if (current_line_len + 1 + rem_len <= w) {
                    printf(" %s", rem);
                    current_line_len += 1 + rem_len;
                } else {
                    printf("\n%s", rem);
                    current_line_len = rem_len;
                }
                word_idx = 0;
            }
            if (c == '\n' || c == '\r') {
                if (!word_found_on_line) {
                    if (in_paragraph) {
                        if (current_line_len > 0) printf("\n");
                        current_line_len = 0;
                        in_paragraph = 0;
                    }
                }
                word_found_on_line = 0;
            }
        }
    }
    if (word_idx > 0) {
        if (!in_paragraph) {
            if (!first_paragraph) printf("\n");
            in_paragraph = 1;
            first_paragraph = 0;
            current_line_len = 0;
        }
        word[word_idx] = '\0';
        int len = word_idx;
        int start = 0;
        while (len > w) {
            if (current_line_len > 0) printf("\n");
            for (int i = 0; i < w; i++) putchar(word[start + i]);
            printf("\n");
            start += w; len -= w; current_line_len = 0;
        }
        char *rem = word + start;
        int rem_len = len;
        if (current_line_len == 0) {
            printf("%s", rem);
            current_line_len = rem_len;
        } else if (current_line_len + 1 + rem_len <= w) {
            printf(" %s", rem);
            current_line_len += 1 + rem_len;
        } else {
            printf("\n%s", rem);
            current_line_len = rem_len;
        }
    }
    if (current_line_len > 0) printf("\n");

    return 0;
}
