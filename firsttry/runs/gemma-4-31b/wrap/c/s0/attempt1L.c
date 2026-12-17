#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main(void) {
    char line_buf[10000];
    if (!fgets(line_buf, sizeof(line_buf), stdin)) return 0;

    if (line_buf[0] == '\0' || line_buf[0] == '\n' || line_buf[0] == '\r') {
        printf("ERR\n"); return 0;
    }
    if (line_buf[0] == '0' || line_buf[0] == '-' || line_buf[0] == '+') {
        printf("ERR\n"); return 0;
    }
    char *endptr;
    int W = (int)strtol(line_buf, &endptr, 10);
    if (W < 1 || W > 200) { printf("ERR\n"); return 0; }
    while (*endptr && (*endptr == ' ' || *endptr == '\n' || *endptr == '\r')) endptr++;
    if (*endptr != '\0') { printf("ERR\n"); return 0; }

    int first_paragraph = 1;
    int in_paragraph = 0;
    int current_line_len = 0;

    while (fgets(line_buf, sizeof(line_buf), stdin)) {
        int has_word_on_line = 0;
        char *p = line_buf;
        while (*p) {
            while (*p && isspace((unsigned char)*p)) p++;
            if (*p == '\0' || *p == '\n' || *p == '\r') break;
            
            has_word_on_line = 1;
            char word[10000];
            int wlen = 0;
            while (*p && !isspace((unsigned char)*p)) {
                word[wlen++] = *p++;
            }
            word[wlen] = '\0';

            if (!first_paragraph && !in_paragraph) {
                if (current_line_len > 0) printf("\n");
                printf("\n");
            }
            in_paragraph = 1;
            first_paragraph = 0;

            if (current_line_len > 0) {
                if (current_line_len + 1 + wlen <= W) {
                    printf(" %s", word);
                    current_line_len += 1 + wlen;
                    continue;
                } else {
                    printf("\n");
                    current_line_len = 0;
                }
            }

            int start = 0;
            while (start < wlen) {
                if (wlen - start >= W) {
                    printf("%.*s\n", W, word + start);
                    start += W;
                    current_line_len = 0;
                } else {
                    printf("%.*s", wlen - start, word + start);
                    current_line_len = wlen - start;
                    start = wlen;
                }
            }
        }
        if (!has_word_on_line) in_paragraph = 0;
    }
    if (current_line_len > 0) printf("\n");
    return 0;
}
