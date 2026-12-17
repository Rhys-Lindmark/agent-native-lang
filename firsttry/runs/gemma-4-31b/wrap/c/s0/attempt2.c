#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main(void) {
    char line_buf[1024];
    if (!fgets(line_buf, sizeof(line_buf), stdin)) return 0;
    if (line_buf[0] == '\0' || line_buf[0] == '\n' || line_buf[0] == '\r') { printf("ERR\n"); return 0; }
    if (line_buf[0] == '0' || line_buf[0] == '-' || line_buf[0] == '+') { printf("ERR\n"); return 0; }
    char *endptr;
    int W = (int)strtol(line_buf, &endptr, 10);
    if (W < 1 || W > 200) { printf("ERR\n"); return 0; }
    while (*endptr && (*endptr == ' ' || *endptr == '\n' || *endptr == '\r')) endptr++;
    if (*endptr != '\0') { printf("ERR\n"); return 0; }

    int first_paragraph = 1, in_paragraph = 0, current_line_len = 0;
    char word[10000];
    int word_pos = 0, c;
    int line_has_word = 0;

    while ((c = getchar()) != EOF) {
        if (c == ' ' || c == '\t') {
            if (word_pos > 0) {
                line_has_word = 1;
                word[word_pos] = '\0';
                if (!first_paragraph && !in_paragraph) {
                    if (current_line_len > 0) printf("\n");
                    printf("\n");
                }
                in_paragraph = 1; first_paragraph = 0;
                if (current_line_len > 0 && current_line_len + 1 + word_pos <= W) {
                    printf(" %s", word); current_line_len += 1 + word_pos;
                } else {
                    if (current_line_len > 0) printf("\n");
                    current_line_len = 0;
                    int start = 0;
                    while (start < word_pos) {
                        if (word_pos - start >= W) { printf("%.*s\n", W, word + start); start += W; current_line_len = 0; }
                        else { printf("%.*s", word_pos - start, word + start); current_line_len = word_pos - start; start = word_pos; }
                    }
                }
                word_pos = 0;
            }
        } else if (c == '\n' || c == '\r') {
            if (word_pos > 0) {
                line_has_word = 1;
                word[word_pos] = '\0';
                if (!first_paragraph && !in_paragraph) {
                    if (current_line_len > 0) printf("\n");
                    printf("\n");
                }
                in_paragraph = 1; first_paragraph = 0;
                if (current_line_len > 0 && current_line_len + 1 + word_pos <= W) {
                    printf(" %s", word); current_line_len += 1 + word_pos;
                } else {
                    if (current_line_len > 0) printf("\n");
                    current_line_len = 0;
                    int start = 0;
                    while (start < word_pos) {
                        if (word_pos - start >= W) { printf("%.*s\n", W, word + start); start += W; current_line_len = 0; }
                        else { printf("%.*s", word_pos - start, word + start); current_line_len = word_pos - start; start = word_pos; }
                    }
                }
                word_pos = 0;
            }
            if (!line_has_word) in_paragraph = 0;
            line_has_word = 0;
        } else {
            if (word_pos < 9999) word[word_pos++] = (char)c;
        }
    }
    if (word_pos > 0) {
        word[word_pos] = '\0';
        if (!first_paragraph && !in_paragraph) {
            if (current_line_len > 0) printf("\n");
            printf("\n");
        }
        in_paragraph = 1; first_paragraph = 0;
        if (current_line_len > 0 && current_line_len + 1 + word_pos <= W) {
            printf(" %s", word); current_line_len += 1 + word_pos;
        } else {
            if (current_line_len > 0) printf("\n");
            current_line_len = 0;
            int start = 0;
            while (start < word_pos) {
                if (word_pos - start >= W) { printf("%.*s\n", W, word + start); start += W; current_line_len = 0; }
                else { printf("%.*s", word_pos - start, word + start); current_line_len = word_pos - start; start = word_pos; }
            }
        }
    }
    if (current_line_len > 0) printf("\n");
    return 0;
}
