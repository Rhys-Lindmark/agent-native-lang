#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/**
 * Task: Word-wrap text to a width W.
 * Paragraphs are separated by one or more lines containing no words.
 * Words longer than W are split into W-sized chunks.
 * Paragraphs are separated by exactly one empty line.
 */

int main() {
    char width_str[32];
    if (!fgets(width_str, sizeof(width_str), stdin)) return 0;

    // Validate width: 1-200, no sign, no leading zero
    if (width_str[0] == '0' || !isdigit((unsigned char)width_str[0])) {
        printf("ERR\n");
        return 0;
    }
    char *endptr;
    long val = strtol(width_str, &endptr, 10);
    // Ensure no unexpected characters before newline/null
    while (*endptr && *endptr != '\n' && *endptr != '\r') {
        printf("ERR\n");
        return 0;
    }
    if (val < 1 || val > 200) {
        printf("ERR\n");
        return 0;
    }
    int w = (int)val;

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
                // Word boundary reached, process the word
                if (!in_paragraph) {
                    if (!first_paragraph) {
                        printf("\n"); // Paragraph separator
                    }
                    in_paragraph = 1;
                    first_paragraph = 0;
                    current_line_len = 0;
                }

                word[word_idx] = '\0';
                int len = word_idx;
                int start = 0;
                
                // Handle words longer than W
                while (len > w) {
                    if (current_line_len > 0) {
                        printf("\n");
                        current_line_len = 0;
                    }
                    for (int i = 0; i < w; i++) putchar(word[start + i]);
                    printf("\n");
                    start += w;
                    len -= w;
                    current_line_len = 0;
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
                        // A line with no words ends the current paragraph
                        if (current_line_len > 0) {
                            printf("\n");
                        }
                        current_line_len = 0;
                        in_paragraph = 0;
                    }
                }
                word_found_on_line = 0;
            }
        }
    }

    // Process last word if input ended without a delimiter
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

    if (current_line_len > 0) {
        printf("\n");
    }

    return 0;
}

