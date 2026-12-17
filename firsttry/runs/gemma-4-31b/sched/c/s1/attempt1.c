#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    char name[64];
    int64_t priority;
    uint64_t sequence;
} Task;

typedef struct {
    Task *heap;
    int size;
    int capacity;
    uint64_t global_seq;
} PriorityQueue;

PriorityQueue pq = {NULL, 0, 0, 0};

void swap(Task *a, Task *b) {
    Task temp = *a;
    *a = *b;
    *b = temp;
}

int compare(Task a, Task b) {
    if (a.priority > b.priority) return 1;
    if (a.priority < b.priority) return -1;
    if (a.sequence < b.sequence) return 1; // Smaller sequence (earlier) wins
    if (a.sequence > b.sequence) return -1;
    return 0;
}

void push(Task t) {
    if (pq.size == pq.capacity) {
        pq.capacity = pq.capacity == 0 ? 1024 : pq.capacity * 2;
        pq.heap = realloc(pq.heap, sizeof(Task) * pq.capacity);
    }
    pq.heap[pq.size] = t;
    int curr = pq.size++;
    while (curr > 0) {
        int parent = (curr - 1) / 2;
        if (compare(pq.heap[curr], pq.heap[parent]) > 0) {
            swap(&pq.heap[curr], &pq.heap[parent]);
            curr = parent;
        } else break;
    }
}

void pop() {
    if (pq.size == 0) return;
    pq.heap[0] = pq.heap[--pq.size];
    int curr = 0;
    while (2 * curr + 1 < pq.size) {
        int left = 2 * curr + 1;
        int right = 2 * curr + 2;
        int largest = left;
        if (right < pq.size && compare(pq.heap[right], pq.heap[left]) > 0) {
            largest = right;
        }
        if (compare(pq.heap[largest], pq.heap[curr]) > 0) {
            swap(&pq.heap[curr], &pq.heap[largest]);
            curr = largest;
        } else break;
    }
}

int main() {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] == '\n' || line[0] == '\r' || line[0] == '\0') continue;
        
        char cmd[16];
        if (sscanf(line, "%15s", cmd) != 1) continue;

        if (strcmp(cmd, "ADD") == 0) {
            char name[64];
            int64_t p;
            sscanf(line, "%*s %63s %lld", name, &p);
            int exists = 0;
            for (int i = 0; i < pq.size; i++) {
                if (strcmp(pq.heap[i].name, name) == 0) {
                    exists = 1;
                    break;
                }
            }
            if (exists) {
                printf("ERR\n");
            } else {
                Task t;
                strncpy(t.name, name, 63);
                t.name[63] = '\0';
                t.priority = p;
                t.sequence = pq.global_seq++;
                push(t);
                printf("OK\n");
            }
        } else if (strcmp(cmd, "RUN") == 0) {
            if (pq.size == 0) {
                printf("IDLE\n");
            } else {
                printf("%s\n", pq.heap[0].name);
                pop();
            }
        } else if (strcmp(cmd, "PEEK") == 0) {
            if (pq.size == 0) {
                printf("IDLE\n");
            } else {
                printf("%s\n", pq.heap[0].name);
            }
        } else if (strcmp(cmd, "BOOST") == 0) {
            char name[64];
            int64_t d;
            sscanf(line, "%*s %63s %lld", name, &d);
            int found = -1;
            for (int i = 0; i < pq.size; i++) {
                if (strcmp(pq.heap[i].name, name) == 0) {
                    found = i;
                    break;
                }
            }
            if (found == -1) {
                printf("ERR\n");
            } else {
                pq.heap[found].priority += d;
                pq.heap[found].sequence = pq.global_seq++;
                // Re-heapify the whole heap because an arbitrary element changed
                // Since N is small (20k) and BOOST is frequent, a full build-heap is O(N)
                for (int i = (pq.size / 2) - 1; i >= 0; i--) {
                    int curr = i;
                    while (2 * curr + 1 < pq.size) {
                        int left = 2 * curr + 1;
                        int right = 2 * curr + 2;
                        int largest = left;
                        if (right < pq.size && compare(pq.heap[right], pq.heap[left]) > 0) {
                            largest = right;
                        }
                        if (compare(pq.heap[largest], pq.heap[curr]) > 0) {
                            swap(&pq.heap[curr], &pq.heap[largest]);
                            curr = largest;
                        } else break;
                    }
                }
                printf("OK\n");
            }
        } else if (strcmp(cmd, "COUNT") == 0) {
            printf("%d\n", pq.size);
        }
    }

    free(pq.heap);
    return 0;
}
