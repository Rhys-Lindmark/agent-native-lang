#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>
#include <limits.h>

#define MAX_WORD_LEN 256
#define MAX_WORDS 100000

typedef struct {
    char word[MAX_WORD_LEN];
    int count;
} WordCount;

static int wordcmp(const void *a, const void *b) {
    const WordCount *wa = (const WordCount *)a;
    const WordCount *wb = (const WordCount *)b;

    if (wa->count != wb->count)
        return wb->count - wa->count;  // descending by count
    return strcmp(wa->word, wb->word);   // ascending by word
}

int main(void) {
    int k;
    if (scanf("%d", &k) != 1) {
        if (feof(stdin))
            return 0;  // empty input
        fprintf(stderr, "ERR\n");
        return 0;
    }

    // Skip the rest of the first line
    int c;
    while ((c = getchar()) != '\n' && c != EOF)
        ;

    WordCount words[MAX_WORDS];
    int word_count = 0;

    // Buffer for building words
    char word_buf[MAX_WORD_LEN];
    int word_len = 0;

    while ((c = getchar()) != EOF) {
        if (isalnum((unsigned char)c)) {
            // Convert to lowercase and store
            word_buf[word_len++] = tolower((unsigned char)c);
            if (word_len >= MAX_WORD_LEN - 1) {
                // Word too long, skip it
                word_len = 0;
            }
        } else {
            // End of word
            if (word_len > 0) {
                word_buf[word_len] = '\0';

                // Check if word already exists
                int found = 0;
                for (int i = 0; i < word_count; i++) {
                    if (strcmp(words[i].word, word_buf) == 0) {
                        words[i].count++;
                        found = 1;
                        break;
                    }
                }

                // Add new word if not found and we have space
                if (!found && word_count < MAX_WORDS) {
                    strncpy(words[word_count].word, word_buf, MAX_WORD_LEN - 1);
                    words[word_count].word[MAX_WORD_LEN - 1] = '\0';
                    words[word_count].count = 1;
                    word_count++;
                }

                word_len = 0;
            }
        }
    }

    // Handle last word if file doesn't end with non-alnum
    if (word_len > 0 && word_count < MAX_WORDS) {
        word_buf[word_len] = '\0';

        int found = 0;
        for (int i = 0; i < word_count; i++) {
            if (strcmp(words[i].word, word_buf) == 0) {
                words[i].count++;
                found = 1;
                break;
            }
        }

        if (!found) {
            strncpy(words[word_count].word, word_buf, MAX_WORD_LEN - 1);
            words[word_count].word[MAX_WORD_LEN - 1] = '\0';
            words[word_count].count = 1;
            word_count++;
        }
    }

    // Sort words by frequency (descending) and then alphabetically (ascending)
    qsort(words, word_count, sizeof(WordCount), wordcmp);

    // Output up to k words
    int output_count = (k < word_count) ? k : word_count;
    for (int i = 0; i < output_count; i++) {
        printf("%s %d\n", words[i].word, words[i].count);
    }

    return 0;
}
