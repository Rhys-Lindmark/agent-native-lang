#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main(void) {
    // Read first line for width
    char *line = NULL;
    size_t cap = 0;
    ssize_t len = getline(&line, &cap, stdin);
    
    if (len < 0) {
        // No input at all
        free(line);
        return 0;
    }
    
    // Strip trailing newline
    while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
        line[--len] = '\0';
    }
    
    // Validate width: decimal integer 1-200, no sign, no leading zero
    int valid = 1;
    if (len == 0) valid = 0;
    else {
        if (len > 1 && line[0] == '0') valid = 0;
        for (ssize_t i = 0; i < len && valid; i++) {
            if (!isdigit((unsigned char)line[i])) valid = 0;
        }
        if (valid) {
            // parse
            long w = 0;
            for (ssize_t i = 0; i < len; i++) {
                w = w * 10 + (line[i] - '0');
                if (w > 200) { valid = 0; break; }
            }
            if (valid && w < 1) valid = 0;
        }
    }
    
    if (!valid) {
        printf("ERR\n");
        free(line);
        return 0;
    }
    
    int W = 0;
    for (ssize_t i = 0; i < len; i++) W = W * 10 + (line[i] - '0');
    
    free(line);
    line = NULL;
    cap = 0;
    
    // Read rest of input
    // We'll process word by word, tracking paragraphs.
    
    // Output state
    int first_paragraph = 1;
    int paragraph_has_words = 0;
    
    // Current output line buffer
    char *outline = malloc(W + 2);
    int outlen = 0;
    
    // Word buffer
    char *word = malloc(1);
    size_t wordcap = 1;
    size_t wordlen = 0;
    
    // We need to detect paragraph boundaries: lines with no words.
    // Process character by character from stdin.
    
    int c;
    int in_word = 0;
    int current_line_has_word = 0; // for the input line we're reading
    int saw_any_word_in_para = 0;
    
    // We'll accumulate: when we hit end of a line (newline), check if it had words.
    // If a line had no words, it's a paragraph separator.
    
    // Actually let's restructure: read line by line using getline for simplicity.
    
    // Reset for line reading
    char *inpline = NULL;
    size_t inplcap = 0;
    ssize_t inpllen;
    
    // We'll flush paragraph when we see blank line after having words.
    
    // Helper: flush current output line
    // We'll define as macro-like inline
    
    // State:
    // - current paragraph: we accumulate words and wrap
    // - when input line is blank (no words), and we have an active paragraph, end it.
    
    int active_para = 0; // whether we've started outputting a paragraph
    
    while ((inpllen = getline(&inpline, &inplcap, stdin)) >= 0) {
        // Check if this line has any word (non-space, non-newline chars)
        int has_word = 0;
        for (ssize_t i = 0; i < inpllen; i++) {
            char ch = inpline[i];
            if (ch != ' ' && ch != '\n' && ch != '\r' && ch != '\t') {
                // Note: task says word is maximal run of chars other than space and newline.
                // So tab is part of a word? "other than space and newline" - so only ' ' and '\n' are separators.
                // But also '\r'? Let's treat only ' ' and '\n' as separators per spec.
                // Hmm, but \r might appear. Spec says space and newline. Let's be strict: separator is ' ' or '\n'.
                // Actually for robustness, treat only ' ' and '\n' as word separators.
                has_word = 1;
                break;
            }
        }
        // Re-check with strict definition
        has_word = 0;
        for (ssize_t i = 0; i < inpllen; i++) {
            char ch = inpline[i];
            if (ch != ' ' && ch != '\n') {
                has_word = 1;
                break;
            }
        }
        
        if (!has_word) {
            // Blank line: paragraph separator
            if (active_para) {
                // Flush current output line
                if (outlen > 0) {
                    outline[outlen] = '\0';
                    printf("%s\n", outline);
                    outlen = 0;
                }
                active_para = 0;
                first_paragraph = 0; // next paragraph needs blank line before
                // Actually we print blank line between paragraphs when starting next
            }
            continue;
        }
        
        // This line has words. Process it.
        // If we're starting a new paragraph (active_para was 0 and we have content before)
        if (!active_para) {
            if (!first_paragraph) {
                printf("\n");
            }
            active_para = 1;
            first_paragraph = 0;
            outlen = 0;
        }
        
        // Process words in this line
        ssize_t i = 0;
        while (i < inpllen) {
            // Skip spaces
            while (i < inpllen && inpline[i] == ' ') i++;
            if (i >= inpllen) break;
            // Check for newline
            if (inpline[i] == '\n') break;
            
            // Read word
            wordlen = 0;
            while (i < inpllen && inpline[i] != ' ' && inpline[i] != '\n') {
                if (wordlen + 1 >= wordcap) {
                    wordcap *= 2;
                    word = realloc(word, wordcap);
                }
                word[wordlen++] = inpline[i++];
            }
            word[wordlen] = '\0';
            
            // Now place word into output
            if ((int)wordlen > W) {
                // Long word: if current line not empty, flush it
                if (outlen > 0) {
                    outline[outlen] = '\0';
                    printf("%s\n", outline);
                    outlen = 0;
                }
                // Cut into pieces of W
                size_t pos = 0;
                while (wordlen - pos > (size_t)W) {
                    // Print W chars
                    memcpy(outline, word + pos, W);
                    outline[W] = '\0';
                    printf("%s\n", outline);
                    pos += W;
                }
                // Remainder
                size_t rem = wordlen - pos;
                if (rem > 0) {
                    memcpy(outline, word + pos, rem);
                    outlen = (int)rem;
                } else {
                    outlen = 0;
                }
            } else {
                // Word fits in W
                if (outlen == 0) {
                    // Start new line with word
                    memcpy(outline, word, wordlen);
                    outlen = (int)wordlen;
                } else {
                    // Try to add with space
                    if (outlen + 1 + (int)wordlen <= W) {
                        outline[outlen] = ' ';
                        memcpy(outline + outlen + 1, word, wordlen);
                        outlen += 1 + (int)wordlen;
                    } else {
                        // Flush and start new line
                        outline[outlen] = '\0';
                        printf("%s\n", outline);
                        memcpy(outline, word, wordlen);
                        outlen = (int)wordlen;
                    }
                }
            }
        }
    }
    
    // End of input: flush remaining
    if (active_para) {
        if (outlen > 0) {
            outline[outlen] = '\0';
            printf("%s\n", outline);
        }
    }
    
    free(inpline);
    free(outline);
    free(word);
    
    return 0;
}
