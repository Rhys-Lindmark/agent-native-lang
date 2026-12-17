#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    char *name;
    int64_t prio;
    uint64_t seq;   /* eligibility sequence; larger = later */
    int active;
} Task;

static Task *tasks;
static size_t n_tasks, cap_tasks;
static size_t *heap;      /* indices into tasks */
static size_t heap_size, heap_cap;

/* hash map: name -> task index */
typedef struct {
    char *key;
    size_t val;
    int used;
} HEntry;

static HEntry *htab;
static size_t hcap, hcount;

static uint64_t hash_str(const char *s) {
    uint64_t h = 1469598103934665603ULL;
    while (*s) { h ^= (unsigned char)*s++; h *= 1099511628211ULL; }
    return h;
}

static void h_init(size_t cap) {
    hcap = cap;
    hcount = 0;
    htab = calloc(hcap, sizeof(HEntry));
    if (!htab) exit(1);
}

static void h_grow(void) {
    size_t oldcap = hcap;
    HEntry *old = htab;
    hcap = oldcap * 2;
    htab = calloc(hcap, sizeof(HEntry));
    if (!htab) exit(1);
    hcount = 0;
    for (size_t i = 0; i < oldcap; i++) {
        if (old[i].used) {
            size_t h = hash_str(old[i].key) & (hcap - 1);
            while (htab[h].used) h = (h + 1) & (hcap - 1);
            htab[h].used = 1;
            htab[h].key = old[i].key;
            htab[h].val = old[i].val;
            hcount++;
        }
    }
    free(old);
}

static size_t h_find(const char *key) {
    size_t h = hash_str(key) & (hcap - 1);
    while (htab[h].used) {
        if (strcmp(htab[h].key, key) == 0) return htab[h].val;
        h = (h + 1) & (hcap - 1);
    }
    return (size_t)-1;
}

static void h_insert(const char *key, size_t val) {
    if (hcount * 2 >= hcap) h_grow();
    size_t h = hash_str(key) & (hcap - 1);
    while (htab[h].used) h = (h + 1) & (hcap - 1);
    htab[h].used = 1;
    htab[h].key = (char *)key;
    htab[h].val = val;
    hcount++;
}

static void h_remove(const char *key) {
    size_t h = hash_str(key) & (hcap - 1);
    while (htab[h].used) {
        if (strcmp(htab[h].key, key) == 0) {
            htab[h].used = 0;
            hcount--;
            /* rehash cluster */
            size_t j = (h + 1) & (hcap - 1);
            while (htab[j].used) {
                HEntry tmp = htab[j];
                htab[j].used = 0;
                hcount--;
                h_insert(tmp.key, tmp.val);
                j = (j + 1) & (hcap - 1);
            }
            return;
        }
        h = (h + 1) & (hcap - 1);
    }
}

/* heap ordered by (prio desc, seq desc) */
static int better(size_t a, size_t b) {
    if (tasks[a].prio != tasks[b].prio) return tasks[a].prio > tasks[b].prio;
    return tasks[a].seq > tasks[b].seq;
}

static void heap_push(size_t idx) {
    if (heap_size >= heap_cap) {
        heap_cap = heap_cap ? heap_cap * 2 : 16;
        heap = realloc(heap, heap_cap * sizeof(size_t));
        if (!heap) exit(1);
    }
    size_t i = heap_size++;
    heap[i] = idx;
    while (i > 0) {
        size_t p = (i - 1) / 2;
        if (better(heap[i], heap[p])) {
            size_t t = heap[i]; heap[i] = heap[p]; heap[p] = t;
            i = p;
        } else break;
    }
}

static void heap_sift_down(size_t i) {
    for (;;) {
        size_t l = 2 * i + 1, r = 2 * i + 2, best = i;
        if (l < heap_size && better(heap[l], heap[best])) best = l;
        if (r < heap_size && better(heap[r], heap[best])) best = r;
        if (best == i) break;
        size_t t = heap[i]; heap[i] = heap[best]; heap[best] = t;
        i = best;
    }
}

static size_t heap_pop(void) {
    size_t top = heap[0];
    heap_size--;
    if (heap_size > 0) {
        heap[0] = heap[heap_size];
        heap_sift_down(0);
    }
    return top;
}

static size_t heap_top(void) { return heap[0]; }

static uint64_t seq_counter = 0;

static size_t add_task(const char *name, int64_t prio) {
    if (n_tasks >= cap_tasks) {
        cap_tasks = cap_tasks ? cap_tasks * 2 : 32;
        tasks = realloc(tasks, cap_tasks * sizeof(Task));
        if (!tasks) exit(1);
    }
    size_t idx = n_tasks++;
    size_t len = strlen(name);
    tasks[idx].name = malloc(len + 1);
    if (!tasks[idx].name) exit(1);
    memcpy(tasks[idx].name, name, len + 1);
    tasks[idx].prio = prio;
    tasks[idx].seq = ++seq_counter;
    tasks[idx].active = 1;
    return idx;
}

int main(void) {
    h_init(1024);
    char *line = NULL;
    size_t linecap = 0;
    ssize_t len;

    while ((len = getline(&line, &linecap, stdin)) != -1) {
        /* strip newline */
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) line[--len] = '\0';
        if (len == 0) continue;

        /* parse first token */
        char *cmd = line;
        char *sp = strchr(line, ' ');
        if (sp) *sp = '\0';

        if (strcmp(cmd, "ADD") == 0) {
            /* parse name and priority */
            char *name = sp + 1;
            char *sp2 = strchr(name, ' ');
            *sp2 = '\0';
            int64_t p = strtoll(sp2 + 1, NULL, 10);
            if (h_find(name) != (size_t)-1) {
                printf("ERR\n");
            } else {
                size_t idx = add_task(name, p);
                h_insert(tasks[idx].name, idx);
                heap_push(idx);
                printf("OK\n");
            }
        } else if (strcmp(cmd, "RUN") == 0) {
            if (heap_size == 0) {
                printf("IDLE\n");
            } else {
                size_t idx = heap_pop();
                printf("%s\n", tasks[idx].name);
                h_remove(tasks[idx].name);
                tasks[idx].active = 0;
                free(tasks[idx].name);
                tasks[idx].name = NULL;
            }
        } else if (strcmp(cmd, "PEEK") == 0) {
            if (heap_size == 0) printf("IDLE\n");
            else printf("%s\n", tasks[heap_top()].name);
        } else if (strcmp(cmd, "BOOST") == 0) {
            char *name = sp + 1;
            char *sp2 = strchr(name, ' ');
            *sp2 = '\0';
            int64_t d = strtoll(sp2 + 1, NULL, 10);
            size_t idx = h_find(name);
            if (idx == (size_t)-1) {
                printf("ERR\n");
            } else {
                tasks[idx].prio += d;
                tasks[idx].seq = ++seq_counter;
                /* since priority increased, sift up from its position.
                   find its position in heap: linear scan is O(n) which for
                   20000 commands is fine. */
                size_t pos = 0;
                for (size_t i = 0; i < heap_size; i++) {
                    if (heap[i] == idx) { pos = i; break; }
                }
                while (pos > 0) {
                    size_t par = (pos - 1) / 2;
                    if (better(heap[pos], heap[par])) {
                        size_t t = heap[pos]; heap[pos] = heap[par]; heap[par] = t;
                        pos = par;
                    } else break;
                }
                printf("OK\n");
            }
        } else if (strcmp(cmd, "COUNT") == 0) {
            printf("%zu\n", heap_size);
        }
    }
    free(line);
    return 0;
}
