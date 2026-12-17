#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_TASKS 10000
#define MAX_NAME_LEN 64
#define MAX_DEPS 100

typedef struct {
    char name[MAX_NAME_LEN + 1];
    char deps[MAX_DEPS][MAX_NAME_LEN + 1];
    int num_deps;
    int visited;
    int in_stack;
} Task;

Task tasks[MAX_TASKS];
int num_tasks = 0;

int find_task(const char *name) {
    for (int i = 0; i < num_tasks; i++) {
        if (strcmp(tasks[i].name, name) == 0) {
            return i;
        }
    }
    if (num_tasks >= MAX_TASKS) {
        fprintf(stderr, "ERR\n");
        exit(0);
    }
    strcpy(tasks[num_tasks].name, name);
    tasks[num_tasks].num_deps = 0;
    tasks[num_tasks].visited = 0;
    tasks[num_tasks].in_stack = 0;
    return num_tasks++;
}

void add_dependency(int task_idx, const char *dep_name) {
    for (int i = 0; i < tasks[task_idx].num_deps; i++) {
        if (strcmp(tasks[task_idx].deps[i], dep_name) == 0) {
            return;
        }
    }
    if (tasks[task_idx].num_deps >= MAX_DEPS) {
        fprintf(stderr, "ERR\n");
        exit(0);
    }
    strcpy(tasks[task_idx].deps[tasks[task_idx].num_deps++], dep_name);
}

int compare_tasks(const void *a, const void *b) {
    return strcmp(((const Task *)a)->name, ((const Task *)b)->name);
}

int has_cycle = 0;

int dfs(int idx) {
    if (tasks[idx].in_stack) {
        has_cycle = 1;
        return 1;
    }
    if (tasks[idx].visited) {
        return 0;
    }
    tasks[idx].visited = 1;
    tasks[idx].in_stack = 1;
    for (int i = 0; i < tasks[idx].num_deps; i++) {
        int dep_idx = find_task(tasks[idx].deps[i]);
        if (dfs(dep_idx)) {
            return 1;
        }
    }
    tasks[idx].in_stack = 0;
    return 0;
}

void check_cycles() {
    for (int i = 0; i < num_tasks; i++) {
        if (!tasks[i].visited) {
            if (dfs(i)) {
                return;
            }
        }
    }
}

void topological_sort() {
    check_cycles();
    if (has_cycle) {
        printf("CYCLE\n");
        return;
    }

    qsort(tasks, num_tasks, sizeof(Task), compare_tasks);

    int *in_degree = calloc(num_tasks, sizeof(int));
    for (int i = 0; i < num_tasks; i++) {
        for (int j = 0; j < tasks[i].num_deps; j++) {
            int dep_idx = find_task(tasks[i].deps[j]);
            in_degree[dep_idx]++;
        }
    }

    int done = 0;
    while (done < num_tasks) {
        // Find all ready tasks (in_degree == 0)
        int ready_count = 0;
        int ready[MAX_TASKS];
        for (int i = 0; i < num_tasks; i++) {
            if (in_degree[i] == 0) {
                ready[ready_count++] = i;
            }
        }

        if (ready_count == 0) {
            printf("CYCLE\n");
            free(in_degree);
            return;
        }

        // Sort ready tasks lexicographically
        qsort(ready, ready_count, sizeof(int), [](const void *a, const void *b) {
            return strcmp(tasks[*(int*)a].name, tasks[*(int*)b].name);
        });

        // Process the first ready task
        printf("%s\n", tasks[ready[0]].name);
        in_degree[ready[0]] = -1;
        done++;

        // Decrement in_degree for all its dependencies
        for (int i = 0; i < tasks[ready[0]].num_deps; i++) {
            int dep_idx = find_task(tasks[ready[0]].deps[i]);
            in_degree[dep_idx]--;
        }
    }
    free(in_degree);
}

int main() {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] == '\n' || line[0] == '\r') continue;
        char *colon = strchr(line, ':');
        if (!colon) continue;
        *colon = '\0';
        char *name = line;
        while (isspace((unsigned char)*name)) name++;
        int name_len = strlen(name);
        while (name_len > 0 && isspace((unsigned char)name[name_len - 1])) {
            name_len--;
        }
        name[name_len] = '\0';
        if (name_len == 0) continue;

        int task_idx = find_task(name);
        char *p = colon + 1;
        while (*p) {
            while (isspace((unsigned char)*p)) p++;
            if (*p == '\0' || *p == '\n' || *p == '\r') break;
            char *dep_start = p;
            while (*p && !isspace((unsigned char)*p)) p++;
            int dep_len = p - dep_start;
            if (dep_len > 0) {
                char dep_name[MAX_NAME_LEN + 1];
                strncpy(dep_name, dep_start, dep_len);
                dep_name[dep_len] = '\0';
                add_dependency(task_idx, dep_name);
            }
        }
    }

    topological_sort();
    return 0;
}
