#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *name;
    char **deps;
    int ndeps;
    int capdeps;
    int indeg;
    int visited; /* 0=unvisited,1=in progress,2=done for cycle check */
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
    if (ntasks == captasks) {
        captasks = captasks ? captasks * 2 : 16;
        tasks = realloc(tasks, (size_t)captasks * sizeof(Task));
        if (!tasks) exit(0);
    }
    Task *t = &tasks[ntasks];
    t->name = strdup(name);
    t->deps = NULL;
    t->ndeps = 0;
    t->capdeps = 0;
    t->indeg = 0;
    t->visited = 0;
    return ntasks++;
}

static void add_dep(int task, const char *dep) {
    int didx = add_task(dep);
    Task *t = &tasks[task];
    for (int i = 0; i < t->ndeps; i++) {
        if (strcmp(t->deps[i], dep) == 0) return;
    }
    if (t->ndeps == t->capdeps) {
        t->capdeps = t->capdeps ? t->capdeps * 2 : 4;
        t->deps = realloc(t->deps, (size_t)t->capdeps * sizeof(char *));
        if (!t->deps) exit(0);
    }
    t->deps[t->ndeps++] = strdup(dep);
    (void)didx;
}

static int cmp_str(const void *a, const void *b) {
    const char *sa = *(const char * const *)a;
    const char *sb = *(const char * const *)b;
    return strcmp(sa, sb);
}

/* Min-heap of task indices, ordered by name */
static int *heap = NULL;
static int heapsize = 0;
static int heapcap = 0;

static int heap_less(int a, int b) {
    return strcmp(tasks[a].name, tasks[b].name) < 0;
}

static void heap_push(int idx) {
    if (heapsize == heapcap) {
        heapcap = heapcap ? heapcap * 2 : 16;
        heap = realloc(heap, (size_t)heapcap * sizeof(int));
        if (!heap) exit(0);
    }
    int i = heapsize++;
    heap[i] = idx;
    while (i > 0) {
        int p = (i - 1) / 2;
        if (heap_less(heap[i], heap[p])) {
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
            int l = 2*i + 1, r = 2*i + 2, smallest = i;
            if (l < heapsize && heap_less(heap[l], heap[smallest])) smallest = l;
            if (r < heapsize && heap_less(heap[r], heap[smallest])) smallest = r;
            if (smallest != i) {
                int tmp = heap[i]; heap[i] = heap[smallest]; heap[smallest] = tmp;
                i = smallest;
            } else break;
        }
    }
    return top;
}

/* cycle detection via DFS */
static int dfs_cycle(int u) {
    tasks[u].visited = 1;
    for (int i = 0; i < tasks[u].ndeps; i++) {
        int v = find_task(tasks[u].deps[i]);
        if (v < 0) continue;
        if (tasks[v].visited == 1) return 1;
        if (tasks[v].visited == 0) {
            if (dfs_cycle(v)) return 1;
        }
    }
    tasks[u].visited = 2;
    return 0;
}

int main(void) {
    char *line = NULL;
    size_t linecap = 0;
    ssize_t len;

    while ((len = getline(&line, &linecap, stdin)) != -1) {
        /* strip newline */
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) line[--len] = '\0';
        /* skip blank lines */
        char *p = line;
        while (*p && isspace((unsigned char)*p)) p++;
        if (*p == '\0') continue;

        /* parse name up to ':' */
        char *colon = strchr(p, ':');
        if (!colon) continue;
        *colon = '\0';
        /* trim name */
        char *name_start = p;
        while (*name_start && isspace((unsigned char)*name_start)) name_start++;
        char *name_end = name_start + strlen(name_start);
        while (name_end > name_start && isspace((unsigned char)name_end[-1])) name_end--;
        *name_end = '\0';
        if (*name_start == '\0') continue;

        int tidx = add_task(name_start);

        /* parse deps */
        char *depstr = colon + 1;
        char *save = NULL;
        char *tok = strtok_r(depstr, " \t", &save);
        while (tok) {
            add_dep(tidx, tok);
            tok = strtok_r(NULL, " \t", &save);
        }
    }
    free(line);

    if (ntasks == 0) {
        return 0;
    }

    /* cycle check */
    for (int i = 0; i < ntasks; i++) {
        if (tasks[i].visited == 0) {
            if (dfs_cycle(i)) {
                printf("CYCLE\n");
                return 0;
            }
        }
    }

    /* compute indegrees: indeg = number of dependencies (tasks that must come before) */
    for (int i = 0; i < ntasks; i++) {
        tasks[i].indeg = tasks[i].ndeps;
    }

    /* build reverse edges implicitly by scanning: for each task with indeg 0, push */
    for (int i = 0; i < ntasks; i++) {
        if (tasks[i].indeg == 0) heap_push(i);
    }

    int printed = 0;
    while (heapsize > 0) {
        int u = heap_pop();
        printf("%s\n", tasks[u].name);
        printed++;
        /* decrease indeg of tasks that depend on u */
        for (int v = 0; v < ntasks; v++) {
            for (int k = 0; k < tasks[v].ndeps; k++) {
                if (strcmp(tasks[v].deps[k], tasks[u].name) == 0) {
                    tasks[v].indeg--;
                    if (tasks[v].indeg == 0) heap_push(v);
                    break;
                }
            }
        }
    }

    (void)printed;
    return 0;
}
