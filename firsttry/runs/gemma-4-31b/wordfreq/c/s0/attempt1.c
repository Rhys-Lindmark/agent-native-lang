#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *word;
    int count;
} WordFreq;

int compare_word_freq(const void *a, const void *b) {
    const WordFreq *wf1 = (const WordFreq *)a;
    const WordFreq *wf2 = (const WordFreq *)b;
    if (wf1->count != wf2->count) {
        return wf2->count - wf1->count;
    }
    return strcmp(wf1->word, wf2->word);
}

int main(void) {
    int k;
    if (scanf("%d", &k) != 1) {
        return 0;
    }

    WordFreq *freqs = NULL;
    int capacity = 0;
    int unique_words = 0;

    char buf[4096];
    int buf_idx = 0;
    int in_word = 0;

    while (1) {
        int c = getchar();
        if (c == EOF) {
            if (buf_idx > 0) {
                buf[buf_idx] = '\0';
                // Process the last word if it exists
                char *word = buf;
                int found = 0;
                for (int i = 0; i < unique_words; i++) {
                    if (strcmp(freqs[i].word, word) == 0) {
                        freqs[i].count++;
                        found = 1;
                        break;
                    }
                }
                if (!found) {
                    if (unique_words == capacity) {
                        capacity = (capacity == 0) ? 16 : capacity * 2;
                        freqs = realloc(freqs, capacity * sizeof(WordFreq));
                    }
                    freqs[unique_words].word = strdup(word);
                    freqs[unique_words].count = 1;
                    unique_words++;
                }
            }
            break;
        }

        if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')) {
            if (buf_idx < sizeof(buf) - 1) {
                buf[buf_idx++] = (char)c;
            }
            in_word = 1;
        } else if (c >= 'A' && c <= 'Z') {
            if (buf_idx < sizeof(buf) - 1) {
                buf[buf_idx++] = (char)(c + ('a' - 'A'));
            }
            in_word = 1;
        } else {
            if (in_word) {
                buf[buf_idx] = '\0';
                char *word = buf;
                int found = 0;
                for (int i = 0; i < unique_words; i++) {
                    if (strcmp(freqs[i].word, word) == 0) {
                        freqs[i].count++;
                        found = 1;
                        break;
                    }
                }
                if (!found) {
                    if (unique_words == capacity) {
                        capacity = (capacity == 0) ? 16 : capacity * 2;
                        freqs = realloc(freqs, capacity * sizeof(WordFreq));
                    }
                    freqs[unique_words].word = strdup(word);
                    freqs[unique_words].count = 1;
                    unique_words++;
                }
                buf_idx = 0;
                in_word = 0;
            }
        }
    }

    qsort(freqs, unique_words, sizeof(WordFreq), compare_word_freq);

    int limit = (unique_words < k) ? unique_words : k;
    for (int i = 0; i < limit; i++) {
        printf("%s %d\n", freqs[i].word, freqs[i].count);
    }

    for (int i = 0; i < unique_words; i++) {
        free(freqs[i].word);
    }
    free(freqs);

    return 0;
}
