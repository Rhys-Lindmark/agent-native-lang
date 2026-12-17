#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>

typedef struct {
    char *word;
    int count;
} WordCount;

static int cmp(const void *a, const void *b) {
    const WordCount *wa = (const WordCount *)a;
    const WordCount *wb = (const WordCount *)b;
    if (wa->count != wb->count)
        return wb->count - wa->count;  /* descending by count */
    return strcmp(wa->word, wb->word); /* ascending by word */
}

int main(void) {
    char line[1024];
    if (!fgets(line, sizeof(line), stdin)) {
        printf("ERR\n");
        return 0;
    }
    int k = atoi(line);
    if (k < 0) k = 0;
    if (k > 1000) k = 1000;

    /* Read the rest of stdin into a buffer */
    size_t buf_cap = 8192;
    size_t buf_len = 0;
    char *buf = malloc(buf_cap);
    if (!buf) {
        printf("ERR\n");
        return 0;
    }

    while (1) {
        if (buf_len + 1 >= buf_cap) {
            buf_cap *= 2;
            char *new_buf = realloc(buf, buf_cap);
            if (!new_buf) {
                free(buf);
                printf("ERR\n");
                return 0;
            }
            buf = new_buf;
        }
        int c = fgetc(stdin);
        if (c == EOF) break;
        buf[buf_len++] = (char)c;
    }
    buf[buf_len] = '\0';

    /* Extract words and store them in an array with counts.
       We'll use a simple approach: collect all words, then sort and count.
       But for efficiency with potentially many words, let's use a hash map.
       However, since k <= 1000 and we need top-k, let's just collect all unique words with counts.
       
       Simpler approach: extract all words into a list, sort them, then count runs.
    */

    /* First pass: extract all words into an array of strings */
    size_t max_words = 16;
    size_t num_words = 0;
    char **words = malloc(max_words * sizeof(char *));
    if (!words) {
        free(buf);
        printf("ERR\n");
        return 0;
    }

    size_t i = 0;
    while (i < buf_len) {
        /* Skip non-word characters */
        while (i < buf_len && !(islower((unsigned char)buf[i]) || isdigit((unsigned char)buf[i]))) {
            i++;
        }
        if (i >= buf_len) break;
        
        size_t start = i;
        while (i < buf_len && (islower((unsigned char)buf[i]) || isdigit((unsigned char)buf[i]))) {
            i++;
        }
        size_t len = i - start;
        char *w = malloc(len + 1);
        if (!w) {
            for (size_t j = 0; j < num_words; j++) free(words[j]);
            free(words);
            free(buf);
            printf("ERR\n");
            return 0;
        }
        memcpy(w, buf + start, len);
        w[len] = '\0';
        
        if (num_words >= max_words) {
            max_words *= 2;
            char **new_words = realloc(words, max_words * sizeof(char *));
            if (!new_words) {
                free(w);
                for (size_t j = 0; j < num_words; j++) free(words[j]);
                free(words);
                free(buf);
                printf("ERR\n");
                return 0;
            }
            words = new_words;
        }
        words[num_words++] = w;
    }

    free(buf);

    if (num_words == 0) {
        free(words);
        return 0;
    }

    /* Sort all words alphabetically to group duplicates */
    qsort(words, num_words, sizeof(char *), (int (*)(const void *, const void *))strcmp);

    /* Count frequencies */
    WordCount *counts = malloc(num_words * sizeof(WordCount));
    if (!counts) {
        for (size_t j = 0; j < num_words; j++) free(words[j]);
        free(words);
        printf("ERR\n");
        return 0;
    }
    size_t num_unique = 0;
    for (size_t j = 0; j < num_words; ) {
        size_t start = j;
        while (j < num_words && strcmp(words[start], words[j]) == 0) {
            j++;
        }
        counts[num_unique].word = words[start];
        counts[num_unique].count = (int)(j - start);
        num_unique++;
    }

    /* Free duplicate word pointers (keep only the first occurrence which is stored in counts) */
    /* Actually, we kept words[start] in counts, so we should not free those. 
       The other copies in words[] are duplicates that can be freed. */
    for (size_t j = 0; j < num_words; j++) {
        /* Check if this pointer is one of the unique ones kept in counts */
        int keep = 0;
        for (size_t u = 0; u < num_unique; u++) {
            if (words[j] == counts[u].word) {
                keep = 1;
                break;
            }
        }
        if (!keep) {
            free(words[j]);
        }
    }
    free(words);

    /* Sort by count desc, then word asc */
    qsort(counts, num_unique, sizeof(WordCount), cmp);

    /* Print top k */
    int print_count = (int)num_unique;
    if (print_count > k) print_count = k;
    for (int j = 0; j < print_count; j++) {
        printf("%s %d\n", counts[j].word, counts[j].count);
    }

    /* Free remaining memory */
    for (size_t j = 0; j < num_unique; j++) {
        free(counts[j].word);
    }
    free(counts);

    return 0;
}
