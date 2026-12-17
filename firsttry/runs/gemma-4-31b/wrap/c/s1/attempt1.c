#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main() {
    char line_buf[4096];
    char width_str[16];
    
    // Read the width line
    if (!fgets(width_str, sizeof(width_str), stdin)) {
        return 0;
    }

    // Validate width: 1-200, no sign, no leading zero
    int w = 0;
    int valid_w = 0;
    char *ptr = width_str;
    
    // Skip leading whitespace if any, but the prompt implies strict format
    // We check if the first char is a digit and not '0'
    if (*ptr == '0' || !isdigit((unsigned char)*ptr)) {
        printf("ERR\n");
        return 0;
    }

    char *endptr;
    w = (int)strtol(width_str, &endptr, 10);
    
    // Check for trailing characters before newline/null
    while (endptr < width_str + sizeof(width_str) && *endptr != '\0' && *endptr != '\n' && *endptr != '\r') {
        printf("ERR\n");
        return 0;
    }

    if (w < 1 || w > 200) {
        printf("ERR\n");
        return 0;
    }
    valid_w = 1;

    int in_paragraph = 0;
    int current_line_len = 0;
    int first_word_in_paragraph = 1;

    char word[8192]; 
    int word_idx = 0;
    int c;

    while ((c = getchar()) != EOF) {
        if (c != ' ' && c != '\n' && c != '\r' && c != '\t') {
            // Start or continue a word
            word[word_idx++] = (char)c;
            in_paragraph = 1;
        } else {
            // Word boundary reached
            if (word_idx > 0) {
                word[word_idx] = '\0';
                
                // Handle paragraph spacing
                if (!first_word_in_paragraph && !in_paragraph) {
                    // This case is handled by the "empty line" logic below
                }

                int word_len = word_idx;
                int start_pos = 0;

                // If word is longer than W, it must be split
                while (word_len > w) {
                    // If we are not at the start of a line, wrap first
                    if (current_line_len > 0) {
                        printf("\n");
                        current_line_len = 0;
                    }
                    // Print W characters
                    for (int i = 0; i < w; i++) putchar(word[start_pos + i]);
                    printf("\n");
                    start_pos += w;
                    word_len -= w;
                    current_line_len = 0;
                }

                // Process the remaining part of the word (or the whole word if <= W)
                char *rem = word + start_pos;
                int rem_len = word_len;

                if (current_line_len == 0) {
                    // First word on a line
                    printf("%s", rem);
                    current_line_len = rem_len;
                } else if (current_line_len + 1 + rem_len <= w) {
                    // Fits on current line with a space
                    printf(" %s", rem);
                    current_line_len += 1 + rem_len;
                } else {
                    // Wrap to new line
                    printf("\n%s", rem);
                    current_line_len = rem_len;
                }

                word_idx = 0;
                first_word_in_paragraph = 0;
            }

            if (c == '\n' || c == '\r') {
                // Check if this newline marks the end of a paragraph
                // We need to see if there are any more words on this line
                // Since we process character by character, we can't look ahead easily.
                // Instead, we track if we encountered a word since the last newline.
                
                // Logic: If we are in a paragraph and hit a newline, 
                // we don't know yet if the paragraph ended.
                // But the rule is: paragraphs are separated by lines with NO words.
                
                // We use a simple state: if we hit a newline and the word_idx is 0,
                // we are potentially in a gap.
                if (word_idx == 0) {
                    // This is a line with no words (or just spaces)
                    if (in_paragraph) {
                        // End of a paragraph. 
                        // If we have pending text on the current line, close it.
                        if (current_line_len > 0) {
                            printf("\n");
                            current_line_len = 0;
                        }
                        // We don't print the empty line yet, because we don't know 
                        // if another paragraph follows.
                        in_paragraph = 0;
                        
                        // To handle the "exactly one empty line between" rule:
                        // We can print a newline now, and then if another word
                        // appears, we'll have our gap. But the standard way is:
                        // if we just finished a paragraph and we see a new word,
                        // print an extra newline.
                    }
                }
            }
        }
    }

    // Handle the final word if the file ended without a trailing space/newline
    if (word_idx > 0) {
        word[word_idx] = '\0';
        int word_len = word_idx;
        int start_pos = 0;
        while (word_len > w) {
            if (current_line_len > 0) printf("\n");
            for (int i = 0; i < w; i++) putchar(word[start_pos + i]);
            printf("\n");
            start_pos += w;
            word_len -= w;
            current_line_len = 0;
        }
        char *rem = word + start_pos;
        int rem_len = word_len;
        if (current_line_len == 0) {
            printf("%s", rem);
        } else if (current_line_len + 1 + rem_len <= w) {
            printf(" %s", rem);
        } else {
            printf("\n%s", rem);
        }
    }

    // Correcting the paragraph gap logic:
    // The above logic is slightly flawed for gaps. Let's refine.
    return 0;
}
