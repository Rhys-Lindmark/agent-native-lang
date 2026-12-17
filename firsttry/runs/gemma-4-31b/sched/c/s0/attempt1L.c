#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char name[64];
    long long priority;
    long long sequence;
} Task;

typedef struct {
    Task *data;
    int size;
    int capacity;
} Heap;

typedef struct {
    char name[64];
    long long priority;
    long long sequence;
    int active;
} Registry;

Registry reg[20000];
long long global_seq = 0;

void swap(Task *a, Task *b) {
    Task temp = *a;
    *a = *b;
    *b = temp;
}

int compare(Task a, Task b) {
    if (a.priority != b.priority) return (a.priority > b.priority) ? 1 : -1;
    return (a.sequence < b.sequence) ? 1 : -1;
}

void push(Heap *h, char *name, long long p, long long s) {
    if (h->size == h->capacity) {
        h->capacity *= 2;
        h->data = realloc(h->data, sizeof(Task) * h->capacity);
    }
    h->data[h->size].priority = p;
    h->data[h->size].sequence = s;
    strcpy(h->data[h->size].name, name);
    int curr = h->size++;
    while (curr > 0) {
        int parent = (curr - 1) / 2;
        if (compare(h->data[curr], h->data[parent]) > 0) {
            swap(&h->data[curr], &h->data[parent]);
            curr = parent;
        } else break;
    }
}

void pop(Heap *h) {
    if (h->size == 0) return;
    h->data[0] = h->data[--h->size];
    int curr = 0;
    while (curr * 2 + 1 < h->size) {
        int left = curr * 2 + 1;
        int right = curr * 2 + 2;
        int largest = left;
        if (right < h->size && compare(h->data[right], h->data[left]) > 0) largest = right;
        if (compare(h->data[largest], h->data[curr]) > 0) {
            swap(&h->data[curr], &h->data[largest]);
            curr = largest;
        } else break;
    }
}

int main() {
    Heap h = { .capacity = 20000, .size = 0 };
    h.data = malloc(sizeof(Task) * h.capacity);
    memset(reg, 0, sizeof(reg));

    char cmd[16];
    while (scanf("%s", cmd) != EOF) {
        if (strcmp(cmd, "ADD") == 0) {
            char name[64]; long long p;
            scanf("%s %lld", name, &p);
            int idx = -1;
            for (int i = 0; i < 20000; i++) {
                if (reg[i].active && strcmp(reg[i].name, name) == 0) { idx = i; break; }
            }
            if (idx != -1) printf("ERR\n");
            else {
                int free_idx = -1;
                for (int i = 0; i < 20000; i++) if (!reg[i].active) { free_idx = i; break; }
                strcpy(reg[free_idx].name, name);
                reg[free_idx].priority = p;
                reg[free_idx].sequence = ++global_seq;
                reg[free_idx].active = 1;
                push(&h, name, p, reg[free_idx].sequence);
                printf("OK\n");
            }
        } else if (strcmp(cmd, "RUN") == 0) {
            int found = 0;
            while (h.size > 0) {
                Task top = h.data[0];
                int valid = 0;
                for (int i = 0; i < 20000; i++) {
                    if (reg[i].active && strcmp(reg[i].name, top.name) == 0 && 
                        reg[i].priority == top.priority && reg[i].sequence == top.sequence) {
                        valid = 1; reg[i].active = 0; break;
                    }
                }
                pop(&h);
                if (valid) { printf("%s\n", top.name); found = 1; break; }
            }
            if (!found) printf("IDLE\n");
        } else if (strcmp(cmd, "PEEK") == 0) {
            int found = 0;
            while (h.size > 0) {
                Task top = h.data[0];
                int valid = 0;
                for (int i = 0; i < 20000; i++) {
                    if (reg[i].active && strcmp(reg[i].name, top.name) == 0 && 
                        reg[i].priority == top.priority && reg[i].sequence == top.sequence) {
                        valid = 1; break;
                    }
                }
                if (valid) { printf("%s\n", top.name); found = 1; break; }
                else pop(&h);
            }
            if (!found) printf("IDLE\n");
        } else if (strcmp(cmd, "BOOST") == 0) {
            char name[64]; long long d;
            scanf("%s %lld", name, &d);
            int found = 0;
            for (int i = 0; i < 20000; i++) {
                if (reg[i].active && strcmp(reg[i].name, name) == 0) {
                    reg[i].priority += d;
                    reg[i].sequence = ++global_seq;
                    push(&h, reg[i].name, reg[i].priority, reg[i].sequence);
                    found = 1; break;
                }
            }
            printf(found ? "OK\n" : "ERR\n");
        } else if (strcmp(cmd, "COUNT") == 0) {
            int c = 0;
            for (int i = 0; i < 20000; i++) if (reg[i].active) c++;
            printf("%d\n", c);
        }
    }
    free(h.data);
    return 0;
}
