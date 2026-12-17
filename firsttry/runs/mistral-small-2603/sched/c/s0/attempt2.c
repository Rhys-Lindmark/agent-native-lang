#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <errno.h>

#define MAX_NAME_LEN 64
#define MAX_COMMANDS 20000

typedef struct {
    char name[MAX_NAME_LEN];
    int64_t priority;
    size_t order;
} Task;

typedef struct {
    Task* tasks;
    size_t capacity;
    size_t size;
    size_t order_counter;
} PriorityQueue;

void init_queue(PriorityQueue* q) {
    q->tasks = NULL;
    q->capacity = 0;
    q->size = 0;
    q->order_counter = 0;
}

void free_queue(PriorityQueue* q) {
    free(q->tasks);
    q->tasks = NULL;
    q->capacity = 0;
    q->size = 0;
}

void swap_tasks(Task* a, Task* b) {
    Task tmp = *a;
    *a = *b;
    *b = tmp;
}

void heapify_up(PriorityQueue* q, size_t index) {
    while (index > 0) {
        size_t parent = (index - 1) / 2;
        if (q->tasks[parent].priority > q->tasks[index].priority ||
            (q->tasks[parent].priority == q->tasks[index].priority &&
             q->tasks[parent].order > q->tasks[index].order)) {
            swap_tasks(&q->tasks[parent], &q->tasks[index]);
            index = parent;
        } else {
            break;
        }
    }
}

void heapify_down(PriorityQueue* q, size_t index) {
    size_t left, right, smallest;
    while (1) {
        left = 2 * index + 1;
        right = 2 * index + 2;
        smallest = index;

        if (left < q->size &&
            (q->tasks[left].priority < q->tasks[smallest].priority ||
             (q->tasks[left].priority == q->tasks[smallest].priority &&
              q->tasks[left].order < q->tasks[smallest].order))) {
            smallest = left;
        }

        if (right < q->size &&
            (q->tasks[right].priority < q->tasks[smallest].priority ||
             (q->tasks[right].priority == q->tasks[smallest].priority &&
              q->tasks[right].order < q->tasks[smallest].order))) {
            smallest = right;
        }

        if (smallest != index) {
            swap_tasks(&q->tasks[index], &q->tasks[smallest]);
            index = smallest;
        } else {
            break;
        }
    }
}

int add_task(PriorityQueue* q, const char* name, int64_t priority) {
    // Check if task already exists
    for (size_t i = 0; i < q->size; i++) {
        if (strcmp(q->tasks[i].name, name) == 0) {
            return 0;
        }
    }

    // Resize if needed
    if (q->size >= q->capacity) {
        size_t new_capacity = q->capacity == 0 ? 16 : q->capacity * 2;
        Task* new_tasks = realloc(q->tasks, new_capacity * sizeof(Task));
        if (!new_tasks) {
            return 0;
        }
        q->tasks = new_tasks;
        q->capacity = new_capacity;
    }

    // Add new task
    strncpy(q->tasks[q->size].name, name, MAX_NAME_LEN - 1);
    q->tasks[q->size].name[MAX_NAME_LEN - 1] = '\0';
    q->tasks[q->size].priority = priority;
    q->tasks[q->size].order = q->order_counter++;
    q->size++;

    // Heapify up
    heapify_up(q, q->size - 1);
    return 1;
}

int boost_task(PriorityQueue* q, const char* name, int64_t delta) {
    for (size_t i = 0; i < q->size; i++) {
        if (strcmp(q->tasks[i].name, name) == 0) {
            q->tasks[i].priority += delta;
            q->tasks[i].order = q->order_counter++;
            heapify_up(q, i);
            heapify_down(q, i);
            return 1;
        }
    }
    return 0;
}

int run_task(PriorityQueue* q, char* name) {
    if (q->size == 0) {
        return -1;
    }

    strcpy(name, q->tasks[0].name);
    swap_tasks(&q->tasks[0], &q->tasks[q->size - 1]);
    q->size--;
    if (q->size > 0) {
        heapify_down(q, 0);
    }
    return 1;
}

int peek_task(PriorityQueue* q, char* name) {
    if (q->size == 0) {
        return -1;
    }
    strcpy(name, q->tasks[0].name);
    return 1;
}

size_t count_tasks(PriorityQueue* q) {
    return q->size;
}

int main() {
    PriorityQueue q;
    init_queue(&q);

    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        // Skip empty lines
        if (line[0] == '\n') {
            continue;
        }

        // Remove trailing newline
        line[strcspn(line, "\n")] = '\0';

        char cmd[16];
        if (sscanf(line, "%15s", cmd) != 1) {
            continue;
        }

        if (strcmp(cmd, "ADD") == 0) {
            char name[MAX_NAME_LEN];
            int priority;
            if (sscanf(line, "ADD %63s %d", name, &priority) == 2) {
                if (add_task(&q, name, (int64_t)priority)) {
                    puts("OK");
                } else {
                    puts("ERR");
                }
            }
        } else if (strcmp(cmd, "RUN") == 0) {
            char name[MAX_NAME_LEN];
            int result = run_task(&q, name);
            if (result == 1) {
                puts(name);
            } else {
                puts("IDLE");
            }
        } else if (strcmp(cmd, "PEEK") == 0) {
            char name[MAX_NAME_LEN];
            int result = peek_task(&q, name);
            if (result == 1) {
                puts(name);
            } else {
                puts("IDLE");
            }
        } else if (strcmp(cmd, "BOOST") == 0) {
            char name[MAX_NAME_LEN];
            int64_t delta;
            if (sscanf(line, "BOOST %63s %lld", name, (long long*)&delta) == 2) {
                if (boost_task(&q, name, delta)) {
                    puts("OK");
                } else {
                    puts("ERR");
                }
            }
        } else if (strcmp(cmd, "COUNT") == 0) {
            printf("%zu\n", count_tasks(&q));
        }
    }

    free_queue(&q);
    return 0;
}
