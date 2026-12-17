#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main(void) {
    char line_buf[1024];
    if (!fgets(line_buf, sizeof(line_buf), stdin)) return 0;

    // Validate W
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

    int in_paragraph = 0;
    int first_paragraph = 1;
    int current_line_len = 0;
    char word[10000]; 
    int word_pos = 0;

    int c;
    while (1) {
        c = getchar();
        if (c == EOF || c == ' ' || c == '\n' || c == '\r') {
            if (word_pos > 0) {
                word[word_pos] = '\0';
                if (!first_paragraph && !in_paragraph) printf("\n");
                in_paragraph = 1;
                first_paragraph = 0;

                int len = word_pos;
                int start = 0;

                // If not at start of line, check if word fits with a space
                if (current_line_len > 0) {
                    if (current_line_len + 1 + len <= W) {
                        printf(" %s", word);
                        current_line_len += 1 + len;
                        word_pos = 0;
                        continue;
                    } else {
                        printf("\n");
                        current_line_len = 0;
                    }
                }

                // Word is too long for current line or we are at start of line
                while (start < len) {
                    if (len - start >= W) {
                        printf("%.*s\n", W, word + start);
                        start += W;
                        current_line_len = 0;
                    } else {
                        printf("%.*s", len - start, word + start);
                        current_line_len = len - start;
                        start = len;
                    }
                }
                word_pos = 0;
            }
            if (c == '\n' || c == '\r') {
                // Check if this line is empty to potentially end paragraph
                // But a paragraph ends only if the WHOLE line is empty/spaces
                // We need to detect if a line had any words.
            }
        } else {
            word[word_pos++] = (char)c;
        }
        
        // Special handling for paragraph detection: 
        // A paragraph is a run of lines containing at least one word.
        // We need to know when a line ends to see if it was "empty".
        if (c == '\n' || c == '\r') {
            // If we just finished a line and no word was added to the buffer 
            // AND no word was printed on this line, the paragraph might have ended.
            // However, the simplest way is to track if the current line of input had words.
        }
    }
    return 0;
}
