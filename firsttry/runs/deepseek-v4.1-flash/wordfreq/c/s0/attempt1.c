#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *word;
    long count;
} Entry;

static int cmp_entry(const void *a, const void *b) {
    const Entry *ea = (const Entry *)a;
    const Entry *eb = (const Entry *)b;
    if (ea->count != eb->count) {
        return (ea->count < eb->count) ? 1 : -1;
    }
    return strcmp(ea->word, eb->word);
}

int main(void) {
    int k = 0;
    if (scanf("%d", &k) != 1) {
        printf("ERR\n");
        return 0;
    }
    int c;
    while ((c = getchar()) != EOF && c != '\n') {
        /* skip rest of first line */
    }
    if (k < 0) k = 0;

    size_t cap = 1024, size = 0;
    Entry *entries = malloc(cap * sizeof(Entry));
    if (!entries) { printf("ERR\n"); return 0; }

    /* hash table for fast lookup */
    size_t hcap = 2048;
    long *htab = malloc(hcap * sizeof(long));
    if (!htab) { free(entries); printf("ERR\n"); return 0; }
    for (size_t i = 0; i < hcap; i++) htab[i] = -1;

    char buf[4096];
    size_t blen = 0;

    int in_word = 0;

    while ((c = getchar()) != EOF) {
        int is_word_char = 0;
        char ch = 0;
        if (c >= 'a' && c <= 'z') { is_word_char = 1; ch = (char)c; }
        else if (c >= 'A' && c <= 'Z') { is_word_char = 1; ch = (char)(c - 'A' + 'a'); }
        else if (c >= '0' && c <= '9') { is_word_char = 1; ch = (char)c; }

        if (is_word_char) {
            if (blen < sizeof(buf) - 1) {
                buf[blen++] = ch;
            }
            in_word = 1;
        } else {
            if (in_word) {
                buf[blen] = '\0';
                /* lookup/insert */
                unsigned long h = 1469598103934665603UL;
                for (size_t i = 0; i < blen; i++) {
                    h ^= (unsigned char)buf[i];
                    h *= 1099511628211UL;
                }
                size_t idx = h & (hcap - 1);
                long found = -1;
                while (htab[idx] != -1) {
                    if (strcmp(entries[htab[idx]].word, buf) == 0) {
                        found = htab[idx];
                        break;
                    }
                    idx = (idx + 1) & (hcap - 1);
                }
                if (found >= 0) {
                    entries[found].count++;
                } else {
                    if (size == cap) {
                        cap *= 2;
                        Entry *ne = realloc(entries, cap * sizeof(Entry));
                        if (!ne) { printf("ERR\n"); return 0; }
                        entries = ne;
                    }
                    char *w = malloc(blen + 1);
                    if (!w) { printf("ERR\n"); return 0; }
                    memcpy(w, buf, blen + 1);
                    entries[size].word = w;
                    entries[size].count = 1;
                    htab[idx] = (long)size;
                    size++;
                    /* grow hash table if load factor high */
                    if (size * 2 > hcap) {
                        size_t nhcap = hcap * 2;
                        long *nhtab = malloc(nhcap * sizeof(long));
                        if (!nhtab) { printf("ERR\n"); return 0; }
                        for (size_t i = 0; i < nhcap; i++) nhtab[i] = -1;
                        for (size_t i = 0; i < size; i++) {
                            unsigned long hh = 1469598103934665603UL;
                            const char *s = entries[i].word;
                            while (*s) {
                                hh ^= (unsigned char)*s++;
                                hh *= 1099511628211UL;
                            }
                            size_t j = hh & (nhcap - 1);
                            while (nhtab[j] != -1) j = (j + 1) & (nhcap - 1);
                            nhtab[j] = (long)i;
                        }
                        free(htab);
                        htab = nhtab;
                        hcap = nhcap;
                    }
                }
                blen = 0;
                in_word = 0;
            }
        }
    }

    if (in_word) {
        buf[blen] = '\0';
        unsigned long h = 1469598103934665603UL;
        for (size_t i = 0; i < blen; i++) {
            h ^= (unsigned char)buf[i];
            h *= 1099511628211UL;
        }
        size_t idx = h & (hcap - 1);
        long found = -1;
        while (htab[idx] != -1) {
            if (strcmp(entries[htab[idx]].word, buf) == 0) {
                found = htab[idx];
                break;
            }
            idx = (idx + 1) & (hcap - 1);
        }
        if (found >= 0) {
            entries[found].count++;
        } else {
            if (size == cap) {
                cap *= 2;
                Entry *ne = realloc(entries, cap * sizeof(Entry));
                if (!ne) { printf("ERR\n"); return 0; }
                entries = ne;
            }
            char *w = malloc(blen + 1);
            if (!w) { printf("ERR\n"); return 0; }
            memcpy(w, buf, blen + 1);
            entries[size].word = w;
            entries[size].count = 1;
            htab[idx] = (long)size;
            size++;
        }
    }

    qsort(entries, size, sizeof(Entry), cmp_entry);

    size_t limit = (size_t)k < size ? (size_t)k : size;
    for (size_t i = 0; i < limit; i++) {
        printf("%s %ld\n", entries[i].word, entries[i].count);
    }

    for (size_t i = 0; i < size; i++) free(entries[i].word);
    free(entries);
    free(htab);
    return 0;
}
