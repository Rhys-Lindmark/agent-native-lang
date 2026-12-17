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

    int c;
    while ((c = getchar()) != EOF) {
        if (isspace(c)) {
            if (word_len > 0) {
                if (!first_word_in_line) {
                    // Check if adding this word would exceed the width
                    if (word_len > width) {
                        // Handle word longer than width
                        if (!first_word_in_line) {
                            putchar('\n');
                            first_word_in_line = 1;
                        }
                        // Split the word
                        int remaining = word_len;
                        int pos = 0;
                        while (remaining > 0) {
                            int chunk_len = (remaining > width) ? width : remaining;
                            fwrite(word + pos, 1, chunk_len, stdout);
                            putchar('\n');
                            pos += chunk_len;
                            remaining -= chunk_len;
                            first_word_in_line = 1;
                        }
                    } else {
                        // Try to add the word to current line
                        if (strlen(word) + (first_word_in_line ? 0 : 1) + word_len <= width) {
                            if (!first_word_in_line) putchar(' ');
                            printf("%s", word);
                            first_word_in_line = 0;
                        } else {
                            putchar('\n');
                            printf("%s", word);
                            first_word_in_line = 0;
                        }
                    }
                } else {
                    // First word in line
                    if (word_len > width) {
                        // Split the word
                        int remaining = word_len;
                        int pos = 0;
                        while (remaining > 0) {
                            int chunk_len = (remaining > width) ? width : remaining;
                            fwrite(word + pos, 1, chunk_len, stdout);
                            putchar('\n');
                            pos += chunk_len;
                            remaining -= chunk_len;
                        }
                        first_word_in_line = 1;
                    } else {
                        printf("%s", word);
                        first_word_in_line = 0;
                    }
                }
                word_len = 0;
            }

            // Handle paragraph separation
            if (c == '\n') {
                // Check if we're between paragraphs
                int next_char;
                while ((next_char = getchar()) != EOF && isspace(next_char)) {
                    if (next_char == '\n') {
                        // Potential paragraph separator
                        if (paragraph_started) {
                            // End of paragraph
                            putchar('\n');
                            first_word_in_paragraph = 1;
                            paragraph_started = 0;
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
            } else {
                // Word too long, but we'll handle it when we finish the word
            }
            paragraph_started = 1;
        }
    }

    // Process the last word if any
    if (word_len > 0) {
        if (!first_word_in_line) {
            if (word_len > width) {
                if (!first_word_in_line) {
                    putchar('\n');
                }
                int remaining = word_len;
                int pos = 0;
                while (remaining > 0) {
                    int chunk_len = (remaining > width) ? width : remaining;
                    fwrite(word + pos, 1, chunk_len, stdout);
                    putchar('\n');
                    pos += chunk_len;
                    remaining -= chunk_len;
                }
            } else {
                if (strlen(word) + 1 + word_len <= width) {
                    putchar(' ');
                    printf("%s", word);
                } else {
                    putchar('\n');
                    printf("%s", word);
                }
            }
        } else {
            if (word_len > width) {
                int remaining = word_len;
                int pos = 0;
                while (remaining > 0) {
                    int chunk_len = (remaining > width) ? width : remaining;
                    fwrite(word + pos, 1, chunk_len, stdout);
                    putchar('\n');
                    pos += chunk_len;
                    remaining -= chunk_len;
                }
            } else {
                printf("%s", word);
            }
        }
    }

    // Add final newline if we printed anything
    if (!first_word_in_line || paragraph_started) {
        putchar('\n');
    }

    return 0;
}
