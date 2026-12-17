#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Read a line from stdin into dynamically allocated buffer.
   Returns NULL on EOF or error, otherwise returns pointer to line (without trailing newline).
   Caller must free the returned string. */
static char *read_line(void) {
    size_t cap = 256;
    size_t len = 0;
    char *buf = malloc(cap);
    if (!buf) return NULL;
    
    int c;
    while ((c = getchar()) != EOF && c != '\n') {
        if (len + 1 >= cap) {
            cap *= 2;
            char *newbuf = realloc(buf, cap);
            if (!newbuf) { free(buf); return NULL; }
            buf = newbuf;
        }
        buf[len++] = (char)c;
    }
    if (c == EOF && len == 0) {
        free(buf);
        return NULL;
    }
    buf[len] = '\0';
    return buf;
}

int main(void) {
    /* Read first line: width W */
    char *wline = read_line();
    if (!wline) {
        printf("ERR\n");
        return 0;
    }
    
    /* Validate W: decimal integer from 1 to 200, no sign, no leading zero */
    int valid = 1;
    size_t wlen = strlen(wline);
    if (wlen == 0) {
        valid = 0;
    } else {
        for (size_t i = 0; i < wlen; i++) {
            if (!isdigit((unsigned char)wline[i])) {
                valid = 0;
                break;
            }
        }
        if (valid && wlen > 1 && wline[0] == '0') {
            valid = 0;
        }
        if (valid) {
            long val = strtol(wline, NULL, 10);
            if (val < 1 || val > 200) {
                valid = 0;
            }
        }
    }
    
    if (!valid) {
        printf("ERR\n");
        free(wline);
        return 0;
    }
    
    int W = atoi(wline);
    free(wline);
    
    /* Now process the rest of the input */
    /* We need to group lines into paragraphs separated by empty/whitespace-only lines */
    /* A paragraph is a run of lines that contain at least one word */
    /* Words are maximal runs of non-space, non-newline characters */
    
    /* Strategy: 
       - Read all remaining lines
       - Identify paragraphs: sequences of consecutive lines each having at least one word
       - For each paragraph, extract all words in order
       - Greedily wrap words to width W
       - Print wrapped lines with blank line between paragraphs
    */
    
    /* First, collect all remaining lines and determine which have words */
    typedef struct {
        char **lines;
        int count;
        int capacity;
    } LineList;
    
    LineList ll = {NULL, 0, 0};
    
    char *line;
    while ((line = read_line()) != NULL) {
        if (ll.count >= ll.capacity) {
            int newcap = ll.capacity ? ll.capacity * 2 : 16;
            char **newlines = realloc(ll.lines, newcap * sizeof(char*));
            if (!newlines) {
                for (int i = 0; i < ll.count; i++) free(ll.lines[i]);
                free(ll.lines);
                printf("ERR\n");
                return 0;
            }
            ll.lines = newlines;
            ll.capacity = newcap;
        }
        ll.lines[ll.count++] = line;
    }
    
    if (ll.count == 0) {
        /* No text after width line */
        free(ll.lines);
        return 0;
    }
    
    /* Helper: check if a line has at least one word */
    static inline int line_has_word(const char *s) {
        while (*s) {
            if (*s != ' ') return 1;
            s++;
        }
        return 0;
    }
    
    /* Find paragraphs: groups of consecutive lines with words, separated by lines without words */
    /* We'll iterate through lines, collecting words per paragraph */
    
    int para_count = 0;
    int first_para = 1;
    
    /* We'll process paragraph by paragraph */
    int i = 0;
    while (i < ll.count) {
        /* Skip lines without words */
        while (i < ll.count && !line_has_word(ll.lines[i])) {
            i++;
        }
        
        if (i >= ll.count) break;
        
        /* Start of a paragraph: collect all consecutive lines with words */
        int start_i = i;
        while (i < ll.count && line_has_word(ll.lines[i])) {
            i++;
        }
        int end_i = i; /* exclusive */
        
        /* Extract all words from lines[start_i .. end_i-1] */
        /* Store words in a dynamic array */
        typedef struct {
            char **words;
            int count;
            int capacity;
        } WordList;
        
        WordList wl = {NULL, 0, 0};
        
        for (int j = start_i; j < end_i; j++) {
            const char *s = ll.lines[j];
            while (*s) {
                /* Skip spaces */
                while (*s == ' ') s++;
                if (*s == '\0') break;
                
                /* Found start of a word */
                const char *word_start = s;
                while (*s && *s != ' ') s++;
                size_t word_len = (size_t)(s - word_start);
                
                char *word = malloc(word_len + 1);
                if (!word) {
                    for (int k = 0; k < wl.count; k++) free(wl.words[k]);
                    free(wl.words);
                    for (int k = 0; k < ll.count; k++) free(ll.lines[k]);
                    free(ll.lines);
                    printf("ERR\n");
                    return 0;
                }
                memcpy(word, word_start, word_len);
                word[word_len] = '\0';
                
                if (wl.count >= wl.capacity) {
                    int newcap = wl.capacity ? wl.capacity * 2 : 32;
                    char **newwords = realloc(wl.words, newcap * sizeof(char*));
                    if (!newwords) {
                        free(word);
                        for (int k = 0; k < wl.count; k++) free(wl.words[k]);
                        free(wl.words);
                        for (int k = 0; k < ll.count; k++) free(ll.lines[k]);
                        free(ll.lines);
                        printf("ERR\n");
                        return 0;
                    }
                    wl.words = newwords;
                    wl.capacity = newcap;
                }
                wl.words[wl.count++] = word;
            }
        }
        
        /* Now greedily wrap wl.words[0..wl.count-1] to width W */
        if (wl.count > 0) {
            if (!first_para) {
                printf("\n");
            }
            first_para = 0;
            
            int current_len = 0;
            int first_in_line = 1;
            
            for (int w = 0; w < wl.count; w++) {
                const char *word = wl.words[w];
                int word_len = (int)strlen(word);
                
                if (word_len > W) {
                    /* Long word: needs special handling */
                    /* If current line is not empty, finish it first */
                    if (!first_in_line) {
                        printf("\n");
                        current_len = 0;
                        first_in_line = 1;
                    }
                    
                    /* Cut word into pieces of exactly W characters */
                    int pos = 0;
                    while (pos < word_len) {
                        int piece_len = word_len - pos;
                        if (piece_len > W) piece_len = W;
                        
                        fwrite(word + pos, 1, piece_len, stdout);
                        printf("\n");
                        pos += piece_len;
                    }
                    
                    /* After printing the last piece, we're at the start of a new line */
                    current_len = 0;
                    first_in_line = 1;
                } else {
                    /* Normal word */
                    if (first_in_line) {
                        /* Put word on new line */
                        printf("%s", word);
                        current_len = word_len;
                        first_in_line = 0;
                    } else {
                        /* Try to add space + word */
                        if (current_len + 1 + word_len <= W) {
                            printf(" %s", word);
                            current_len += 1 + word_len;
                        } else {
                            printf("\n%s", word);
                            current_len = word_len;
                            first_in_line = 0;
                        }
                    }
                }
            }
            
            /* End of paragraph: print final newline if there was content */
            if (!first_in_line) {
                printf("\n");
            }
        }
        
        /* Free words */
        for (int k = 0; k < wl.count; k++) free(wl.words[k]);
        free(wl.words);
    }
    
    /* Free lines */
    for (int k = 0; k < ll.count; k++) free(ll.lines[k]);
    free(ll.lines);
    
    return 0;
}
