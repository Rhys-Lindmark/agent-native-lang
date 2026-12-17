#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <limits.h>

#define MAX_NAME_LEN 256
#define MAX_COMMANDS 20000

typedef struct Task {
    char name[MAX_NAME_LEN];
    long long priority;
    long long original_priority; // For BOOST operations that increase priority
    unsigned int order; // To break ties for same priority (earlier added comes first)
} Task;

typedef struct PriorityQueue {
    Task* tasks;
    size_t size;
    size_t capacity;
} PriorityQueue;

static unsigned int global_order = 0;

void init_queue(PriorityQueue* q, size_t capacity) {
    q->tasks = malloc(capacity * sizeof(Task));
    q->size = 0;
    q->capacity = capacity;
}

void free_queue(PriorityQueue* q) {
    free(q->tasks);
}

void swap_tasks(Task* a, Task* b) {
    Task temp = *a;
    *a = *b;
    *b = temp;
}

void heapify_up(PriorityQueue* q, size_t index) {
    while (index > 0) {
        size_t parent = (index - 1) / 2;
        if (q->tasks[index].priority > q->tasks[parent].priority ||
            (q->tasks[index].priority == q->tasks[parent].priority &&
             q->tasks[index].order < q->tasks[parent].order)) {
            swap_tasks(&q->tasks[index], &q->tasks[parent]);
            index = parent;
        } else {
            break;
        }
    }
}

void heapify_down(PriorityQueue* q, size_t index) {
    size_t left, right, largest;
    while (1) {
        left = 2 * index + 1;
        right = 2 * index + 2;
        largest = index;

        if (left < q->size &&
            (q->tasks[left].priority > q->tasks[largest].priority ||
             (q->tasks[left].priority == q->tasks[largest].priority &&
              q->tasks[left].order < q->tasks[largest].order))) {
            largest = left;
        }

        if (right < q->size &&
            (q->tasks[right].priority > q->tasks[largest].priority ||
             (q->tasks[right].priority == q->tasks[largest].priority &&
              q->tasks[right].order < q->tasks[largest].order))) {
            largest = right;
        }

        if (largest != index) {
            swap_tasks(&q->tasks[index], &q->tasks[largest]);
            index = largest;
        } else {
            break;
        }
    }
}

bool add_task(PriorityQueue* q, const char* name, long long priority) {
    // Check if task already exists
    for (size_t i = 0; i < q->size; i++) {
        if (strcmp(q->tasks[i].name, name) == 0) {
            return false;
        }
    }

    if (q->size >= q->capacity) {
        return false; // Shouldn't happen per problem constraints
    }

    Task new_task;
    strncpy(new_task.name, name, MAX_NAME_LEN - 1);
    new_task.name[MAX_NAME_LEN - 1] = '\0';
    new_task.priority = priority;
    new_task.original_priority = priority;
    new_task.order = global_order++;

    q->tasks[q->size++] = new_task;
    heapify_up(q, q->size - 1);
    return true;
}

bool boost_task(PriorityQueue* q, const char* name, long long d) {
    for (size_t i = 0; i < q->size; i++) {
        if (strcmp(q->tasks[i].name, name) == 0) {
            q->tasks[i].priority += d;
            q->tasks[i].original_priority = q->tasks[i].priority; // Update original
            q->tasks[i].order = global_order++; // Make it count as eligible now

            // Need to re-heapify from this position
            heapify_up(q, i);
            heapify_down(q, i);
            return true;
        }
    }
    return false;
}

Task* peek_highest_priority(PriorityQueue* q) {
    if (q->size == 0) {
        return NULL;
    }
    return &q->tasks[0];
}

Task remove_highest_priority(PriorityQueue* q) {
    if (q->size == 0) {
        Task empty = {0};
        empty.name[0] = '\0';
        return empty;
    }

    Task result = q->tasks[0];
    q->tasks[0] = q->tasks[--q->size];
    heapify_down(q, 0);
    return result;
}

int main() {
    PriorityQueue queue;
    init_queue(&queue, MAX_COMMANDS);

    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] == '\n') continue; // Skip empty lines

        char command[16];
        if (sscanf(line, "%15s", command) != 1) continue;

        if (strcmp(command, "ADD") == 0) {
            char name[MAX_NAME_LEN];
            long long priority;
            if (sscanf(line, "ADD %255s %lld", name, &priority) == 2) {
                if (add_task(&queue, name, priority)) {
                    puts("OK");
                } else {
                    puts("ERR");
                }
            }
        } else if (strcmp(command, "RUN") == 0) {
            Task* task = peek_highest_priority(&queue);
            if (task == NULL) {
                puts("IDLE");
            } else {
                Task removed = remove_highest_priority(&queue);
                printf("%s\n", removed.name);
            }
        } else if (strcmp(command, "PEEK") == 0) {
            Task* task = peek_highest_priority(&queue);
            if (task == NULL) {
                puts("IDLE");
            } else {
                printf("%s\n", task->name);
            }
        } else if (strcmp(command, "BOOST") == 0) {
            char name[MAX_NAME_LEN];
            long long d;
            if (sscanf(line, "BOOST %255s %lld", name, &d) == 2) {
                if (boost_task(&queue, name, d)) {
                    puts("OK");
                } else {
                    puts("ERR");
                }
            }
        } else if (strcmp(command, "COUNT") == 0) {
            printf("%zu\n", queue.size);
        }
    }

    free_queue(&queue);
    return 0;
}
