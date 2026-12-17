#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_TASKS 4096
#define MAX_TOKENS 128
#define MAX_TOKEN_LEN 64

typedef struct Task {
    char name[MAX_TOKEN_LEN + 1];
    char deps[MAX_TOKENS][MAX_TOKEN_LEN + 1];
    int dep_count;
    int visited;
} Task;

Task tasks[MAX_TASKS];
int task_count = 0;

int find_task(const char *name) {
    for (int i = 0; i < task_count; i++) {
        if (strcmp(tasks[i].name, name) == 0) {
            return i;
        }
    }
    return -1;
}

int add_task(const char *name) {
    int idx = find_task(name);
    if (idx == -1) {
        if (task_count >= MAX_TASKS) {
            return -1;
        }
        strncpy(tasks[task_count].name, name, MAX_TOKEN_LEN);
        tasks[task_count].name[MAX_TOKEN_LEN] = '\0';
        tasks[task_count].dep_count = 0;
        tasks[task_count].visited = 0;
        idx = task_count++;
    }
    return idx;
}

void add_dependency(int task_idx, const char *dep) {
    Task *task = &tasks[task_idx];
    for (int i = 0; i < task->dep_count; i++) {
        if (strcmp(task->deps[i], dep) == 0) {
            return;
        }
    }
    if (task->dep_count >= MAX_TOKENS) {
        return;
    }
    strncpy(task->deps[task->dep_count], dep, MAX_TOKEN_LEN);
    task->deps[task->dep_count][MAX_TOKEN_LEN] = '\0';
    task->dep_count++;
}

int is_cycle(int task_idx, int *visited, int *recursion_stack) {
    if (!visited[task_idx]) {
        visited[task_idx] = 1;
        recursion_stack[task_idx] = 1;

        for (int i = 0; i < tasks[task_idx].dep_count; i++) {
            int dep_idx = find_task(tasks[task_idx].deps[i]);
            if (dep_idx == -1) continue;
            if (!visited[dep_idx] && is_cycle(dep_idx, visited, recursion_stack)) {
                return 1;
            } else if (recursion_stack[dep_idx]) {
                return 1;
            }
        }
    }
    recursion_stack[task_idx] = 0;
    return 0;
}

int has_cycle() {
    int visited[MAX_TASKS] = {0};
    int recursion_stack[MAX_TASKS] = {0};

    for (int i = 0; i < task_count; i++) {
        if (!visited[i]) {
            if (is_cycle(i, visited, recursion_stack)) {
                return 1;
            }
        }
    }
    return 0;
}

int compare_tasks(const void *a, const void *b) {
    return strcmp(((const Task *)a)->name, ((const Task *)b)->name);
}

void process_input() {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        size_t len = strlen(line);
        if (len == 0 || line[0] == '\n') continue;

        if (len > 0 && line[len - 1] == '\n') {
            line[len - 1] = '\0';
        }

        char *colon = strchr(line, ':');
        if (!colon) continue;

        *colon = '\0';
        char *name = line;

        int task_idx = add_task(name);
        if (task_idx == -1) continue;

        char *token = colon + 1;
        while (*token) {
            while (isspace((unsigned char)*token)) token++;
            if (*token == '\0') break;

            char *end = token;
            while (*end && !isspace((unsigned char)*end)) end++;

            if (end - token > MAX_TOKEN_LEN) {
                token = end;
                continue;
            }

            char dep[MAX_TOKEN_LEN + 1];
            strncpy(dep, token, end - token);
            dep[end - token] = '\0';
            token = end;

            int dep_idx = add_task(dep);
            if (dep_idx != -1) {
                add_dependency(task_idx, dep);
            }
        }
    }
}

int all_deps_processed(int task_idx, int *processed) {
    for (int i = 0; i < tasks[task_idx].dep_count; i++) {
        int dep_idx = find_task(tasks[task_idx].deps[i]);
        if (dep_idx == -1 || !processed[dep_idx]) {
            return 0;
        }
    }
    return 1;
}

void topological_sort() {
    int processed[MAX_TASKS] = {0};
    int remaining = task_count;
    char *result[MAX_TASKS];
    int result_count = 0;

    while (remaining > 0) {
        int selected = -1;

        for (int i = 0; i < task_count; i++) {
            if (!processed[i] && all_deps_processed(i, processed)) {
                if (selected == -1 || strcmp(tasks[i].name, tasks[selected].name) < 0) {
                    selected = i;
                }
            }
        }

        if (selected == -1) {
            printf("CYCLE\n");
            return;
        }

        processed[selected] = 1;
        result[result_count++] = tasks[selected].name;
        remaining--;
    }

    for (int i = 0; i < result_count; i++) {
        printf("%s\n", result[i]);
    }
}

int main() {
    process_input();
    if (has_cycle()) {
        printf("CYCLE\n");
        return 0;
    }
    topological_sort();
    return 0;
}
