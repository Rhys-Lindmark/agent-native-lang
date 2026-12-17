#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *name;
    int *deps;
    int ndeps;
    int capdeps;
    int indeg;
    int *rev;
    int nrev;
    int caprev;
    int printed;
} Task;

static Task *tasks = NULL;
static int ntasks = 0;
static int captasks = 0;

static int find_task(const char *name) {
    for (int i = 0; i < ntasks; i++) {
        if (strcmp(tasks[i].name, name) == 0) return i;
    }
    return -1;
}

static int add_task(const char *name) {
    int idx = find_task(name);
    if (idx >= 0) return idx;
    if (ntasks >= captasks) {
        captasks = captasks ? captasks * 2 : 16;
        tasks = realloc(tasks, (size_t)captasks * sizeof(Task));
        if (!tasks) { fprintf(stderr, "ERR\n"); exit(0); }
    }
    Task *t = &tasks[ntasks];
    t->name = strdup(name);
    t->deps = NULL;
    t->ndeps = 0;
    t->capdeps = 0;
    t->indeg = 0;
    t->rev = NULL;
    t->nrev = 0;
    t->caprev = 0;
    t->printed = 0;
    return ntasks++;
}

static void add_dep(int task, int dep) {
    Task *t = &tasks[task];
    for (int i = 0; i < t->ndeps; i++) {
        if (t->deps[i] == dep) return;
    }
    if (t->ndeps >= t->capdeps) {
        t->capdeps = t->capdeps ? t->capdeps * 2 : 4;
        t->deps = realloc(t->deps, (size_t)t->capdeps * sizeof(int));
        if (!t->deps) { fprintf(stderr, "ERR\n"); exit(0); }
    }
    t->deps[t->ndeps++] = dep;
}

static void add_rev(int task, int dependent) {
    Task *t = &tasks[task];
    if (t->nrev >= t->caprev) {
        t->caprev = t->caprev ? t->caprev * 2 : 4;
        t->rev = realloc(t->rev, (size_t)t->caprev * sizeof(int));
        if (!t->rev) { fprintf(stderr, "ERR\n"); exit(0); }
    }
    t->rev[t->nrev++] = dependent;
}

/* min-heap of task indices ordered by name */
static int *heap = NULL;
static int heapsize = 0;
static int heapcap = 0;

static int name_less(int a, int b) {
    return strcmp(tasks[a].name, tasks[b].name) < 0;
}

static void heap_push(int idx) {
    if (heapsize >= heapcap) {
        heapcap = heapcap ? heapcap * 2 : 16;
        heap = realloc(heap, (size_t)heapcap * sizeof(int));
        if (!heap) { fprintf(stderr, "ERR\n"); exit(0); }
    }
    int i = heapsize++;
    heap[i] = idx;
    while (i > 0) {
        int p = (i - 1) / 2;
        if (name_less(heap[i], heap[p])) {
            int tmp = heap[i]; heap[i] = heap[p]; heap[p] = tmp;
            i = p;
        } else break;
    }
}

static int heap_pop(void) {
    int top = heap[0];
    heapsize--;
    if (heapsize > 0) {
        heap[0] = heap[heapsize];
        int i = 0;
        for (;;) {
            int l = 2 * i + 1, r = 2 * i + 2, smallest = i;
            if (l < heapsize && name_less(heap[l], heap[smallest])) smallest = l;
            if (r < heapsize && name_less(heap[r], heap[smallest])) smallest = r;
            if (smallest != i) {
                int tmp = heap[i]; heap[i] = heap[smallest]; heap[smallest] = tmp;
                i = smallest;
            } else break;
        }
    }
    return top;
}

static int is_name_char(int c) {
    return isalnum((unsigned char)c) || c == '_';
}

int main(void) {
    char *line = NULL;
    size_t linecap = 0;
    ssize_t len;

    while ((len = getline(&line, &linecap, stdin)) != -1) {
        /* strip newline */
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) line[--len] = '\0';
        /* skip leading whitespace */
        char *p = line;
        while (*p && isspace((unsigned char)*p)) p++;
        if (*p == '\0') continue;

        /* parse name */
        char *name_start = p;
        while (*p && is_name_char((unsigned char)*p)) p++;
        if (p == name_start) {
            /* invalid line: skip */
            continue;
        }
        size_t namelen = (size_t)(p - name_start);
        char *name = malloc(namelen + 1);
        if (!name) { fprintf(stderr, "ERR\n"); exit(0); }
        memcpy(name, name_start, namelen);
        name[namelen] = '\0';

        int task = add_task(name);
        free(name);

        /* expect colon */
        while (*p && isspace((unsigned char)*p)) p++;
        if (*p != ':') {
            continue;
        }
        p++;
        /* parse deps */
        for (;;) {
            while (*p && isspace((unsigned char)*p)) p++;
            if (*p == '\0') break;
            char *ds = p;
            while (*p && is_name_char((unsigned char)*p)) p++;
            if (p == ds) {
                /* unexpected char, skip it */
                p++;
                continue;
            }
            size_t dl = (size_t)(p - ds);
            char *dn = malloc(dl + 1);
            if (!dn) { fprintf(stderr, "ERR\n"); exit(0); }
            memcpy(dn, ds, dl);
            dn[dl] = '\0';
            int dep = add_task(dn);
            free(dn);
            add_dep(task, dep);
        }
    }
    free(line);

    /* build reverse edges and indegrees */
    for (int i = 0; i < ntasks; i++) {
        Task *t = &tasks[i];
        /* dedupe deps already done in add_dep */
        t->indeg = t->ndeps;
        for (int j = 0; j < t->ndeps; j++) {
            add_rev(t->deps[j], i);
        }
    }

    for (int i = 0; i < ntasks; i++) {
        if (tasks[i].indeg == 0) heap_push(i);
    }

    int printed = 0;
    int *order = malloc((size_t)ntasks * sizeof(int));
    if (!order) { fprintf(stderr, "ERR\n"); exit(0); }

    while (heapsize > 0) {
        int idx = heap_pop();
        order[printed++] = idx;
        Task *t = &tasks[idx];
        for (int j = 0; j < t->nrev; j++) {
            int dep = t->rev[j];
            tasks[dep].indeg--;
            if (tasks[dep].indeg == 0) heap_push(dep);
        }
    }

    if (printed != ntasks) {
        printf("CYCLE\n");
    } else {
        for (int i = 0; i < printed; i++) {
            printf("%s\n", tasks[order[i]].name);
        }
    }

    /* cleanup (optional) */
    for (int i = 0; i < ntasks; i++) {
        free(tasks[i].name);
        free(tasks[i].deps);
        free(tasks[i].rev);
    }
    free(tasks);
    free(heap);
    free(order);

    return 0;
}
