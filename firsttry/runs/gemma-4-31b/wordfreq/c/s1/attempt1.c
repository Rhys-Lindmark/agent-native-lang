#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *word;
    int count;
} WordFreq;

int compare_word_freq(const void *a, const void *b) {
    WordFreq *wf1 = (WordFreq *)a;
    WordFreq *wf2 = (WordFreq *)b;
    if (wf1->count != wf2->count) {
        return wf2->count - wf1->count;
    }
    return strcmp(wf1->word, wf2->word);
}

int main() {
    int k;
    if (scanf("%d", &k) != 1) {
        return 0;
    }

    WordFreq *freqs = NULL;
    size_t capacity = 0;
    size_t size = 0;

    char buf[4096];
    int reading_word = 0;
    char current_word[4096];
    int word_len = 0;

    while (fgets(buf, sizeof(buf), stdin)) {
        for (int i = 0; buf[i] != '\0'; i++) {
            char c = buf[i];
            if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')) {
                if (word_len < 4095) current_word[word_len++] = c;
                reading_word = 1;
            } else if (c >= 'A' && c <= 'Z') {
                if (word_len < 4095) current_word[word_len++] = (char)tolower((unsigned char)c);
                reading_word = 1;
            } else {
                if (reading_word) {
                    current_word[word_len] = '\0';
                    
                    int found = 0;
                    for (size_t j = 0; j < size; j++) {
                        if (strcmp(freqs[j].word, current_word) == 0) {
                            freqs[j].count++;
                            found = 1;
                            break;
                        }
                    }
                    if (!found) {
                        if (size >= capacity) {
                            capacity = capacity == 0 ? 16 : capacity * 2;
                            freqs = realloc(freqs, capacity * sizeof(WordFreq));
                        }
                        freqs[size].word = strdup(current_word);
                        freqs[size].count = 1;
                        size++;
                    }
                    word_len = 0;
                    reading_word = 0;
                }
            }
        }
    }

    // Handle last word if input ended without a separator
    if (reading_word) {
        current_word[word_len] = '\0';
        int found = 0;
        for (size_t j = 0; j < size; j++) {
            if (strcmp(freqs[j].word, current_word) == 0) {
                freqs[j].count++;
                found = 1;
                break;
            }
        }
        if (!found) {
            if (size >= capacity) {
                capacity = capacity == 0 ? 16 : capacity * 2;
                freqs = realloc(freqs, capacity * sizeof(WordFreq));
            }
            freqs[size].word = strdup(current_word);
            freqs[size].count = 1;
            size++;
        }
    }

    qsort(freqs, size, sizeof(WordFreq), compare_word_freq);

    for (size_t i = 0; i < size && i < (size_t)k; i++) {
        printf("%s %d\n", freqs[i].word, freqs[i].count);
    }

    for (size_t i = 0; i < size; i++) {
        free(freqs[i].word);
    }
    free(freqs);

    return 0;
}
