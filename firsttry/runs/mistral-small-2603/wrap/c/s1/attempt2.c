#include <stdio.h>
#include <ctype.h>
#include <string.h>

#define MAX_LINE_LENGTH 200

int main(void) {
    char line[MAX_LINE_LENGTH + 2];
    int width = -1;
    int first_paragraph = 1;

    // Read width
    if (!fgets(line, sizeof(line), stdin)) {
        return 0; // No input
    }

    // Parse width
    if (sscanf(line, "%d", &width) != 1 || width < 1 || width > 200) {
        puts("ERR");
        return 0;
    }

    int in_paragraph = 0;
    char current_line[MAX_LINE_LENGTH + 1];
    int current_line_len = 0;
    int paragraph_started = 0;

    while (fgets(line, sizeof(line), stdin)) {
        int len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') {
            line[len - 1] = '\0';
            len--;
        }

        // Check if line is empty (after removing newline)
        int has_word = 0;
        for (int i = 0; i < len; i++) {
            if (!isspace(line[i])) {
                has_word = 1;
                break;
            }
        }

        if (!has_word) {
            // Empty line - paragraph separator
            if (in_paragraph) {
                // End current paragraph if we have content
                if (current_line_len > 0) {
                    puts(current_line);
                    current_line_len = 0;
                }
                putchar('\n');
                in_paragraph = 0;
                paragraph_started = 0;
            }
            continue;
        }

        // We're in a paragraph
        if (!paragraph_started) {
            paragraph_started = 1;
            if (!first_paragraph) {
                putchar('\n');
            }
            first_paragraph = 0;
        }
        in_paragraph = 1;

        // Split line into words
        char *word = strtok(line, " \t");
        while (word != NULL) {
            int word_len = strlen(word);

            if (word_len == 0) {
                word = strtok(NULL, " \t");
                continue;
            }

            if (current_line_len == 0) {
                // First word on line
                if (word_len > width) {
                    // Word too long - split it
                    int remaining = word_len;
                    char *ptr = word;
                    while (remaining > width) {
                        fwrite(ptr, 1, width, stdout);
                        putchar('\n');
                        ptr += width;
                        remaining -= width;
                        current_line_len = 0;
                    }
                    // Put the remainder
                    strncpy(current_line, ptr, remaining);
                    current_line[remaining] = '\0';
                    current_line_len = remaining;
                } else {
                    strcpy(current_line, word);
                    current_line_len = word_len;
                }
            } else {
                // Add space and word
                if (current_line_len + 1 + word_len <= width) {
                    current_line[current_line_len] = ' ';
                    strncpy(current_line + current_line_len + 1, word, width - current_line_len - 1);
                    current_line_len += 1 + word_len;
                    current_line[current_line_len] = '\0';
                } else {
                    // Start new line with word
                    puts(current_line);
                    current_line_len = 0;

                    if (word_len > width) {
                        // Word too long - split it
                        int remaining = word_len;
                        char *ptr = word;
                        while (remaining > width) {
                            fwrite(ptr, 1, width, stdout);
                            putchar('\n');
                            ptr += width;
                            remaining -= width;
                            current_line_len = 0;
                        }
                        // Put the remainder
                        strncpy(current_line, ptr, remaining);
                        current_line[remaining] = '\0';
                        current_line_len = remaining;
                    } else {
                        strcpy(current_line, word);
                        current_line_len = word_len;
                    }
                }
            }

            word = strtok(NULL, " \t");
        }
    }

    // Flush any remaining content in current_line
    if (current_line_len > 0) {
        puts(current_line);
    }

    return 0;
}
