#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    char *name;
    int64_t priority;
    uint64_t seq;      /* eligibility order; larger = later */
    int active;
    int heap_idx;      /* position in heap, -1 if not in heap */
} Task;

/* Max-heap ordered by (priority, seq): higher priority first, then larger seq first. */
static Task *tasks = NULL;
static size_t task_cap = 0, task_count = 0;
static int *heap = NULL;
static size_t heap_cap = 0, heap_size = 0;
static uint64_t seq_counter = 0;

/* Hash map: name -> task index */
typedef struct {
    char *key;
    size_t idx;
} HEntry;

static HEntry *htable = NULL;
static size_t hcap = 0, hcount = 0;

static uint64_t hash_str(const char *s) {
    uint64_t h = 1469598103934665603ULL;
    while (*s) { h ^= (unsigned char)*s++; h *= 1099511628211ULL; }
    return h;
}

static void hinit(void) {
    hcap = 1024;
    hcount = 0;
    htable = calloc(hcap, sizeof(HEntry));
}

static void hresize(void) {
    size_t ncap = hcap * 2;
    HEntry *nt = calloc(ncap, sizeof(HEntry));
    for (size_t i = 0; i < hcap; i++) {
        if (htable[i].key) {
            uint64_t h = hash_str(htable[i].key) & (ncap - 1);
            while (nt[h].key) h = (h + 1) & (ncap - 1);
            nt[h] = htable[i];
        }
    }
    free(htable);
    htable = nt;
    hcap = ncap;
}

static HEntry *hfind(const char *name) {
    uint64_t h = hash_str(name) & (hcap - 1);
    while (htable[h].key) {
        if (strcmp(htable[h].key, name) == 0) return &htable[h];
        h = (h + 1) & (hcap - 1);
    }
    return NULL;
}

static void hinsert(const char *name, size_t idx) {
    if ((hcount + 1) * 2 > hcap) hresize();
    uint64_t h = hash_str(name) & (hcap - 1);
    while (htable[h].key) h = (h + 1) & (hcap - 1);
    htable[h].key = strdup(name);
    htable[h].idx = idx;
    hcount++;
}

static void hdelete(const char *name) {
    uint64_t h = hash_str(name) & (hcap - 1);
    while (htable[h].key) {
        if (strcmp(htable[h].key, name) == 0) {
            free(htable[h].key);
            htable[h].key = NULL;
            /* rehash cluster */
            uint64_t j = (h + 1) & (hcap - 1);
            while (htable[j].key) {
                HEntry tmp = htable[j];
                htable[j].key = NULL;
                uint64_t k = hash_str(tmp.key) & (hcap - 1);
                while (htable[k].key) k = (k + 1) & (hcap - 1);
                htable[k] = tmp;
                j = (j + 1) & (hcap - 1);
            }
            hcount--;
            return;
        }
        h = (h + 1) & (hcap - 1);
    }
}

/* Heap helpers */
static int better(size_t a_idx, size_t b_idx) {
    Task *a = &tasks[a_idx], *b = &tasks[b_idx];
    if (a->priority != b->priority) return a->priority > b->priority;
    return a->seq > b->seq;
}

static void heap_swap(size_t i, size_t j) {
    int ti = heap[i], tj = heap[j];
    heap[i] = tj; heap[j] = ti;
    tasks[ti].heap_idx = (int)j;
    tasks[tj].heap_idx = (int)i;
}

static void heap_up(size_t i) {
    while (i > 0) {
        size_t p = (i - 1) / 2;
        if (better(heap[i], heap[p])) {
            heap_swap(i, p);
            i = p;
        } else break;
    }
}

static void heap_down(size_t i) {
    for (;;) {
        size_t l = 2 * i + 1, r = 2 * i + 2, best = i;
        if (l < heap_size && better(heap[l], heap[best])) best = l;
        if (r < heap_size && better(heap[r], heap[best])) best = r;
        if (best != i) { heap_swap(i, best); i = best; }
        else break;
    }
}

static void heap_push(size_t idx) {
    if (heap_size == heap_cap) {
        heap_cap = heap_cap ? heap_cap * 2 : 64;
        heap = realloc(heap, heap_cap * sizeof(int));
    }
    heap[heap_size] = (int)idx;
    tasks[idx].heap_idx = (int)heap_size;
    heap_size++;
    heap_up(heap_size - 1);
}

static void heap_update(size_t idx) {
    int hi = tasks[idx].heap_idx;
    if (hi < 0) return;
    heap_up(hi);
    heap_down(tasks[idx].heap_idx);
}

static size_t heap_pop(void) {
    size_t top = heap[0];
    tasks[top].heap_idx = -1;
    heap_size--;
    if (heap_size > 0) {
        heap[0] = heap[heap_size];
        tasks[heap[0]].heap_idx = 0;
        heap_down(0);
    }
    return top;
}

static size_t new_task(const char *name, int64_t prio) {
    if (task_count == task_cap) {
        task_cap = task_cap ? task_cap * 2 : 64;
        tasks = realloc(tasks, task_cap * sizeof(Task));
    }
    size_t idx = task_count++;
    tasks[idx].name = strdup(name);
    tasks[idx].priority = prio;
    tasks[idx].seq = seq_counter++;
    tasks[idx].active = 1;
    tasks[idx].heap_idx = -1;
    return idx;
}

int main(void) {
    hinit();
    char *line = NULL;
    size_t linecap = 0;
    ssize_t len;

    while ((len = getline(&line, &linecap, stdin)) != -1) {
        /* strip newline */
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) line[--len] = 0;
        if (len == 0) continue;

        char *cmd = line;
        char *sp1 = strchr(cmd, ' ');
        char *arg1 = NULL, *arg2 = NULL;
        if (sp1) {
            *sp1 = 0;
            arg1 = sp1 + 1;
            char *sp2 = strchr(arg1, ' ');
            if (sp2) {
                *sp2 = 0;
                arg2 = sp2 + 1;
            }
        }

        if (strcmp(cmd, "ADD") == 0) {
            if (hfind(arg1)) {
                puts("ERR");
            } else {
                int64_t p = strtoll(arg2, NULL, 10);
                size_t idx = new_task(arg1, p);
                hinsert(arg1, idx);
                heap_push(idx);
                puts("OK");
            }
        } else if (strcmp(cmd, "RUN") == 0) {
            if (heap_size == 0) {
                puts("IDLE");
            } else {
                size_t idx = heap_pop();
                puts(tasks[idx].name);
                hdelete(tasks[idx].name);
                free(tasks[idx].name);
                tasks[idx].name = NULL;
                tasks[idx].active = 0;
            }
        } else if (strcmp(cmd, "PEEK") == 0) {
            if (heap_size == 0) puts("IDLE");
            else puts(tasks[heap[0]].name);
        } else if (strcmp(cmd, "BOOST") == 0) {
            HEntry *e = hfind(arg1);
            if (!e) {
                puts("ERR");
            } else {
                int64_t d = strtoll(arg2, NULL, 10);
                size_t idx = e->idx;
                tasks[idx].priority += d;
                tasks[idx].seq = seq_counter++;
                heap_update(idx);
                puts("OK");
            }
        } else if (strcmp(cmd, "COUNT") == 0) {
            printf("%zu\n", heap_size);
        }
    }

    free(line);
    return 0;
}
