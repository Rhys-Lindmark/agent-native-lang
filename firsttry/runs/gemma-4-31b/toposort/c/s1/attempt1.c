#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct Node {
    int v;
    struct Node *next;
} Node;

typedef struct {
    char name[256];
    Node *head;
    int in_degree;
} Task;

Task *tasks = NULL;
int tasks_cnt = 0;
int tasks_cap = 0;

int get_id(const char *name) {
    for (int i = 0; i < tasks_cnt; i++)
        if (strcmp(tasks[i].name, name) == 0) return i;
    if (tasks_cnt == tasks_cap) {
        tasks_cap = tasks_cap == 0 ? 16 : tasks_cap * 2;
        tasks = realloc(tasks, sizeof(Task) * tasks_cap);
        for (int i = tasks_cnt; i < tasks_cap; i++) {
            tasks[i].head = NULL;
            tasks[i].in_degree = 0;
            tasks[i].name[0] = '\0';
        }
    }
    strncpy(tasks[tasks_cnt].name, name, 255);
    tasks[tasks_cnt].name[255] = '\0';
    tasks[tasks_cnt].head = NULL;
    tasks[tasks_cnt].in_degree = 0;
    return tasks_cnt++;
}

int main() {
    char line[8192];
    while (fgets(line, sizeof(line), stdin)) {
        char *p = line;
        while (isspace(*p)) p++;
        if (*p == '\0' || *p == '\n') continue;
        char name[256];
        if (sscanf(p, "%255[^:]", name) != 1) continue;
        int u = get_id(name);
        char *dep_part = strchr(p, ':');
        if (dep_part) {
            char *token = strtok(dep_part + 1, " \t\n\r");
            while (token) {
                int v = get_id(token);
                Node *curr = tasks[v].head;
                int exists = 0;
                while (curr) {
                    if (curr->v == u) { exists = 1; break; }
                    curr = curr->next;
                }
                if (!exists) {
                    Node *n = malloc(sizeof(Node));
                    n->v = u; n->next = tasks[v].head;
                    tasks[v].head = n;
                    tasks[u].in_degree++;
                }
                token = strtok(NULL, " \t\n\r");
            }
        }
    }

    if (tasks_cnt == 0) return 0;

    int processed = 0;
    while (processed < tasks_cnt) {
        int best = -1;
        for (int i = 0; i < tasks_cnt; i++) {
            if (tasks[i].in_degree == 0) {
                if (best == -1 || strcmp(tasks[i].name, tasks[best].name) < 0)
                    best = i;
            }
        }
        if (best == -1) {
            printf("CYCLE\n");
            return 0;
        }
        printf("%s\n", tasks[best].name);
        processed++;
        tasks[best].in_degree = -1;
        Node *curr = tasks[best].head;
        while (curr) {
            tasks[curr->v].in_degree--;
            curr = curr->next;
        }
    }
    return 0;
}

