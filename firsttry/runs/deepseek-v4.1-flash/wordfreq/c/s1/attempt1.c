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
        return (ea->count < eb->count) ? 1 : -1; // descending count
    }
    return strcmp(ea->word, eb->word); // ascending byte order
}

int main(void) {
    int k;
    if (scanf("%d", &k) != 1) {
        return 0;
    }
    // consume rest of first line
    int c;
    while ((c = getchar()) != EOF && c != '\n') { }

    size_t cap = 1024, n = 0;
    Entry *entries = malloc(cap * sizeof(Entry));
    if (!entries) return 0;

    // hash table for word lookup
    size_t hcap = 1 << 16;
    long *ht = malloc(hcap * sizeof(long));
    if (!ht) { free(entries); return 0; }
    for (size_t i = 0; i < hcap; i++) ht[i] = -1;

    char *buf = NULL;
    size_t bufcap = 0, buflen = 0;

    while ((c = getchar()) != EOF) {
        if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z')) {
            if (c >= 'A' && c <= 'Z') c = c - 'A' + 'a';
            if (buflen + 1 >= bufcap) {
                bufcap = bufcap ? bufcap * 2 : 64;
                char *nb = realloc(buf, bufcap);
                if (!nb) { free(buf); free(entries); free(ht); return 0; }
                buf = nb;
            }
            buf[buflen++] = (char)c;
        } else {
            if (buflen > 0) {
                buf[buflen] = '\0';
                // hash
                unsigned long h = 5381;
                for (size_t i = 0; i < buflen; i++) {
                    h = ((h << 5) + h) + (unsigned char)buf[i];
                }
                size_t idx = h & (hcap - 1);
                while (ht[idx] != -1) {
                    Entry *e = &entries[ht[idx]];
                    if (strcmp(e->word, buf) == 0) {
                        e->count++;
                        goto next_word;
                    }
                    idx = (idx + 1) & (hcap - 1);
                }
                // new word
                if (n == cap) {
                    cap *= 2;
                    Entry *ne = realloc(entries, cap * sizeof(Entry));
                    if (!ne) { free(buf); free(entries); free(ht); return 0; }
                    entries = ne;
                }
                char *w = malloc(buflen + 1);
                if (!w) { free(buf); free(entries); free(ht); return 0; }
                memcpy(w, buf, buflen + 1);
                entries[n].word = w;
                entries[n].count = 1;
                ht[idx] = (long)n;
                n++;
            next_word:
                buflen = 0;
            }
        }
    }
    // flush last word
    if (buflen > 0) {
        buf[buflen] = '\0';
        unsigned long h = 5381;
        for (size_t i = 0; i < buflen; i++) {
            h = ((h << 5) + h) + (unsigned char)buf[i];
        }
        size_t idx = h & (hcap - 1);
        int found = 0;
        while (ht[idx] != -1) {
            Entry *e = &entries[ht[idx]];
            if (strcmp(e->word, buf) == 0) {
                e->count++;
                found = 1;
                break;
            }
            idx = (idx + 1) & (hcap - 1);
        }
        if (!found) {
            if (n == cap) {
                cap *= 2;
                Entry *ne = realloc(entries, cap * sizeof(Entry));
                if (!ne) { free(buf); free(entries); free(ht); return 0; }
                entries = ne;
            }
            char *w = malloc(buflen + 1);
            if (!w) { free(buf); free(entries); free(ht); return 0; }
            memcpy(w, buf, buflen + 1);
            entries[n].word = w;
            entries[n].count = 1;
            ht[idx] = (long)n;
            n++;
        }
    }

    free(buf);
    free(ht);

    qsort(entries, n, sizeof(Entry), cmp_entry);

    long limit = (k < 0) ? 0 : (long)k;
    if ((size_t)limit > n) limit = (long)n;
    for (long i = 0; i < limit; i++) {
        printf("%s %ld\n", entries[i].word, entries[i].count);
    }

    for (size_t i = 0; i < n; i++) free(entries[i].word);
    free(entries);
    return 0;
}
