#include <stdio.h>
#include <ctype.h>
#include <string.h>

#define MAX_WORD_LENGTH 200

int main(void) {
    int width;
    if (scanf("%d", &width) != 1) {
        printf("ERR\n");
        return 0;
    }
    while (getchar() != '\n'); // consume newline after width

    if (width < 1 || width > 200) {
        printf("ERR\n");
        return 0;
    }

    char word[MAX_WORD_LENGTH + 1];
    int word_len = 0;
    int first_word_in_paragraph = 1;
    int first_word_in_line = 1;
    int paragraph_started = 0;
    int line_length = 0;

    int c;
    while ((c = getchar()) != EOF) {
        if (isspace(c)) {
            if (word_len > 0) {
                // Process the word
                if (word_len > width) {
                    // Handle word longer than width
                    if (!first_word_in_line) {
                        putchar('\n');
                        line_length = 0;
                        first_word_in_line = 1;
                    }

                    int remaining = word_len;
                    int pos = 0;
                    while (remaining > 0) {
                        int chunk_len = (remaining > width) ? width : remaining;
                        for (int i = 0; i < chunk_len; i++) {
                            putchar(word[pos + i]);
                        }
                        putchar('\n');
                        line_length = 0;
                        first_word_in_line = 1;
                        pos += chunk_len;
                        remaining -= chunk_len;
                    }
                } else {
                    // Try to add the word to current line
                    if (line_length == 0) {
                        // First word in line
                        for (int i = 0; i < word_len; i++) {
                            putchar(word[i]);
                        }
                        line_length = word_len;
                        first_word_in_line = 0;
                    } else if (line_length + 1 + word_len <= width) {
                        // Add space and word
                        putchar(' ');
                        for (int i = 0; i < word_len; i++) {
                            putchar(word[i]);
                        }
                        line_length += 1 + word_len;
                        first_word_in_line = 0;
                    } else {
                        // New line
                        putchar('\n');
                        for (int i = 0; i < word_len; i++) {
                            putchar(word[i]);
                        }
                        line_length = word_len;
                        first_word_in_line = 0;
                    }
                }
                word_len = 0;
            }

            // Handle paragraph separation
            if (c == '\n') {
                int next_char;
                int has_word = 0;
                while ((next_char = getchar()) != EOF && isspace(next_char)) {
                    if (next_char == '\n') {
                        // Check if this is a paragraph separator
                        if (!has_word && paragraph_started) {
                            // End of paragraph
                            putchar('\n');
                            first_word_in_paragraph = 1;
                            paragraph_started = 0;
                            line_length = 0;
                            first_word_in_line = 1;
                        }
                    }
                }
                if (next_char != EOF) {
                    ungetc(next_char, stdin);
                }
            }
        } else {
            if (word_len < MAX_WORD_LENGTH) {
                word[word_len++] = c;
            }
            paragraph_started = 1;
        }
    }

    // Process the last word if any
    if (word_len > 0) {
        if (word_len > width) {
            if (!first_word_in_line) {
                putchar('\n');
                line_length = 0;
                first_word_in_line = 1;
            }

            int remaining = word_len;
            int pos = 0;
            while (remaining > 0) {
                int chunk_len = (remaining > width) ? width : remaining;
                for (int i = 0; i < chunk_len; i++) {
                    putchar(word[pos + i]);
                }
                putchar('\n');
                line_length = 0;
                first_word_in_line = 1;
                pos += chunk_len;
                remaining -= chunk_len;
            }
        } else {
            if (line_length == 0) {
                for (int i = 0; i < word_len; i++) {
                    putchar(word[i]);
                }
                line_length = word_len;
            } else if (line_length + 1 + word_len <= width) {
                putchar(' ');
                for (int i = 0; i < word_len; i++) {
                    putchar(word[i]);
                }
                line_length += 1 + word_len;
            } else {
                putchar('\n');
                for (int i = 0; i < word_len; i++) {
                    putchar(word[i]);
                }
                line_length = word_len;
            }
        }
    }

    return 0;
}
