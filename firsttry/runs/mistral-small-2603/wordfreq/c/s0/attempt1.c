#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

#define MAX_WORDS 100000
#define MAX_WORD_LEN 100

typedef struct {
    char word[MAX_WORD_LEN + 1];
    int count;
} WordCount;

int compare_counts(const void *a, const void *b) {
    const WordCount *wc1 = (const WordCount *)a;
    const WordCount *wc2 = (const WordCount *)b;

    if (wc1->count != wc2->count) {
        return wc2->count - wc1->count;
    }
    return strcmp(wc1->word, wc2->word);
}

void process_word(WordCount *words, int *word_count, const char *word) {
    for (int i = 0; i < *word_count; i++) {
        if (strcmp(words[i].word, word) == 0) {
            words[i].count++;
            return;
        }
    }

    if (*word_count < MAX_WORDS) {
        strncpy(words[*word_count].word, word, MAX_WORD_LEN);
        words[*word_count].word[MAX_WORD_LEN] = '\0';
        words[*word_count].count = 1;
        (*word_count)++;
    }
}

int main(void) {
    int k;
    if (scanf("%d", &k) != 1) {
        return 0;
    }
    getchar(); // consume the newline after k

    WordCount words[MAX_WORDS];
    int word_count = 0;
    char word[MAX_WORD_LEN + 1];
    int word_pos = 0;

    int c;
    while ((c = getchar()) != EOF) {
        if (word_pos < MAX_WORD_LEN) {
            if (isalnum(c)) {
                word[word_pos++] = tolower(c);
            } else {
                if (word_pos > 0) {
                    word[word_pos] = '\0';
                    process_word(words, &word_count, word);
                    word_pos = 0;
                }
            }
        } else {
            // Word too long, skip remaining characters until separator
            if (!isalnum(c)) {
                word_pos = 0;
            }
        }
    }

    // Process the last word if there's any
    if (word_pos > 0) {
        word[word_pos] = '\0';
        process_word(words, &word_count, word);
    }

    qsort(words, word_count, sizeof(WordCount), compare_counts);

    int output_count = (k < word_count) ? k : word_count;
    for (int i = 0; i < output_count; i++) {
        printf("%s %d\n", words[i].word, words[i].count);
    }

    return 0;
}
