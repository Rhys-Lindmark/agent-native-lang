#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_TASKS 1024
#define MAX_NAME_LEN 64

typedef struct {
    char name[MAX_NAME_LEN];
    int dependencies[MAX_TASKS];
    int dep_count;
    int in_degree;
    int exists;
} Task;

Task tasks[MAX_TASKS];
int task_count = 0;

int get_task_id(const char *name) {
    for (int i = 0; i < task_count; i++) {
        if (strcmp(tasks[i].name, name) == 0) return i;
    }
    if (task_count >= MAX_TASKS) return -1;
    strncpy(tasks[task_count].name, name, MAX_NAME_LEN - 1);
    tasks[task_count].name[MAX_NAME_LEN - 1] = '\0';
    tasks[task_count].dep_count = 0;
    tasks[task_count].in_degree = 0;
    tasks[task_count].exists = 1;
    return task_count++;
}

int main() {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        char *ptr = line;
        while (*ptr == ' ' || *ptr == '\t') ptr++;
        if (*ptr == '\n' || *ptr == '\0' || *ptr == '\r') continue;

        char name_buf[MAX_NAME_LEN];
        int i = 0;
        while (*ptr != ':' && *ptr != '\n' && *ptr != '\0' && i < MAX_NAME_LEN - 1) {
            name_buf[i++] = *ptr++;
        }
        name_buf[i] = '\0';
        if (*ptr == ':') ptr++;

        int u = get_task_id(name_buf);
        if (u == -1) continue;

        char dep_name[MAX_NAME_LEN];
        int dep_idx = 0;
        while (*ptr) {
            if ((*ptr >= 'a' && *ptr <= 'z') || (*ptr >= 'A' && *ptr <= 'Z') || 
                (*ptr >= '0' && *ptr <= '9') || *ptr == '_') {
                if (dep_idx < MAX_NAME_LEN - 1) dep_name[dep_idx++] = *ptr;
                ptr++;
            } else {
                if (dep_idx > 0) {
                    dep_name[dep_idx] = '\0';
                    int v = get_task_id(dep_name);
                    // Check if dependency already added for this task
                    int already = 0;
                    for (int j = 0; j < tasks[u].dep_count; j++) {
                        if (tasks[u].dependencies[j] == v) { already = 1; break; }
                    }
                    if (!already) {
                        tasks[u].dependencies[tasks[u].dep_count++] = v;
                    }
                    dep_idx = 0;
                }
                ptr++;
            }
        }
        if (dep_idx > 0) {
            dep_name[dep_idx] = '\0';
            int v = get_task_id(dep_name);
            int already = 0;
            for (int j = 0; j < tasks[u].dep_count; j++) {
                if (tasks[u].dependencies[j] == v) { already = 1; break; }
            }
            if (!already) tasks[u].dependencies[tasks[u].dep_count++] = v;
        }
    }

    // Calculate in-degrees based on: v depends on u means u -> v
    // The input is "task: dep1 dep2", meaning dep1 -> task
    for (int i = 0; i < task_count; i++) {
        for (int j = 0; j < tasks[i].dep_count; j++) {
            int dep = tasks[i].dependencies[j];
            tasks[i].in_degree++; // This is slightly wrong logic for Kahn's, 
            // but the standard is: task depends on dep, so dep must come first.
            // Edge is dep -> task.
        }
    }
    
    // Correcting in-degree: in_degree[v] = number of tasks u such that v depends on u.
    // In our struct, tasks[i].dependencies contains the things i depends on.
    // So in_degree of i is simply tasks[i].dep_count.
    
    int processed_count = 0;
    int resolved[MAX_TASKS] = {0};

    while (processed_count < task_count) {
        int best_idx = -1;
        for (int i = 0; i < task_count; i++) {
            if (!resolved[i] && tasks[i].in_degree == 0) {
                if (best_idx == -1 || strcmp(tasks[i].name, tasks[best_idx].name) < 0) {
                    best_idx = i;
                }
            }
        }

        if (best_idx == -1) {
            printf("CYCLE\n");
            return 0;
        }

        printf("%s\n", tasks[best_idx].name);
        resolved[best_idx] = 1;
        processed_count++;

        // For every task k that depends on best_idx, decrement k's in_degree
        for (int k = 0; k < task_count; k++) {
            for (int d = 0; d < tasks[k].dep_count; d++) {
                if (tasks[k].dependencies[d] == best_idx) {
                    tasks[k].in_degree--;
                }
            }
        }
    }

    return 0;
}

