#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    char *name;
    int id;
} TaskInfo;

// Hash table for name -> id mapping
#define HASH_SIZE 1024
typedef struct {
    char *key;
    int value;
} HashEntry;

HashEntry hash_table[HASH_SIZE];
int hash_count = 0;

unsigned long hash_string(const char *str) {
    unsigned long hash = 5381;
    int c;
    while ((c = *str++))
        hash = ((hash << 5) + hash) + c;
    return hash % HASH_SIZE;
}

int get_or_create_id(const char *name) {
    unsigned long h = hash_string(name);
    // Linear probing
    for (int i = 0; i < HASH_SIZE; i++) {
        int idx = (h + i) % HASH_SIZE;
        if (hash_table[idx].key == NULL) {
            // Not found, create new
            hash_table[idx].key = strdup(name);
            hash_table[idx].value = hash_count;
            hash_count++;
            return hash_table[idx].value;
        } else if (strcmp(hash_table[idx].key, name) == 0) {
            return hash_table[idx].value;
        }
    }
    // Should not happen with proper sizing
    fprintf(stderr, "Hash table full\n");
    exit(1);
}

// Max tasks estimate: let's use dynamic arrays
#define MAX_TASKS 100000
char *task_names[MAX_TASKS];
int task_count = 0;

// Adjacency list for dependencies: dep_graph[i] contains tasks that depend on i? 
// No, we need: for each task, what does it depend on? And reverse: for each task, who depends on it?
// For topological sort using Kahn's algorithm, we need:
// - in_degree[v]: number of unsatisfied dependencies of v
// - adj[u]: list of tasks v such that v depends on u (i.e., u must come before v)

int in_degree[MAX_TASKS];
bool has_edges[MAX_TASKS]; // To know if a node has been initialized

// Dynamic adjacency lists
typedef struct {
    int *edges;
    int size;
    int capacity;
} AdjList;

AdjList adj_list[MAX_TASKS];

void add_edge(int from, int to) {
    // from must come before to, so to depends on from
    // In our graph representation: edge from -> to means "from is prerequisite of to"
    // We store this in adj_list[from] as an outgoing edge to `to`
    if (adj_list[from].capacity == 0) {
        adj_list[from].capacity = 4;
        adj_list[from].edges = malloc(adj_list[from].capacity * sizeof(int));
    }
    if (adj_list[from].size >= adj_list[from].capacity) {
        adj_list[from].capacity *= 2;
        adj_list[from].edges = realloc(adj_list[from].edges, adj_list[from].capacity * sizeof(int));
    }
    adj_list[from].edges[adj_list[from].size++] = to;
}

// Min-heap for lexicographically smallest ready task
typedef struct {
    int *data;
    int size;
} MinHeap;

MinHeap heap;

void heap_init() {
    heap.data = malloc(MAX_TASKS * sizeof(int));
    heap.size = 0;
}

void heap_push(int id) {
    int pos = heap.size++;
    heap.data[pos] = id;
    while (pos > 0) {
        int parent = (pos - 1) / 2;
        if (strcmp(task_names[heap.data[parent]], task_names[heap.data[pos]]) <= 0) break;
        int tmp = heap.data[parent];
        heap.data[parent] = heap.data[pos];
        heap.data[pos] = tmp;
        pos = parent;
    }
}

int heap_pop() {
    int min = heap.data[0];
    heap.size--;
    if (heap.size > 0) {
        heap.data[0] = heap.data[heap.size];
        int pos = 0;
        while (1) {
            int left = 2 * pos + 1;
            int right = 2 * pos + 2;
            int smallest = pos;
            if (left < heap.size && strcmp(task_names[heap.data[left]], task_names[heap.data[smallest]]) < 0)
                smallest = left;
            if (right < heap.size && strcmp(task_names[heap.data[right]], task_names[heap.data[smallest]]) < 0)
                smallest = right;
            if (smallest == pos) break;
            int tmp = heap.data[pos];
            heap.data[pos] = heap.data[smallest];
            heap.data[smallest] = tmp;
            pos = smallest;
        }
    }
    return min;
}

bool heap_empty() {
    return heap.size == 0;
}

// Parse a line and extract tokens
// Input format: "name: dep1 dep2 ..."
// Names are tokens of letters, digits, underscores.
// Blank lines should be ignored.

void process_line(char *line) {
    // Trim leading whitespace
    char *p = line;
    while (*p && isspace((unsigned char)*p)) p++;
    if (*p == '\0') return; // blank line
    
    // Find the colon
    char *colon = strchr(p, ':');
    if (!colon) {
        // Malformed? The problem says input is of the form "name: deps". 
        // Let's assume well-formed or ignore if no colon? 
        // Actually, if there's no colon, maybe treat whole thing as name with no deps?
        // But spec says "lines of the form name: dep1 dep2 ...". Let's skip malformed lines or try to handle.
        // Safer: skip if no colon found after trimming.
        return;
    }
    
    // Extract name (everything before colon, trimmed)
    char *name_end = colon;
    while (name_end > p && isspace((unsigned char)*(name_end - 1))) name_end--;
    int name_len = name_end - p;
    char *name = malloc(name_len + 1);
    strncpy(name, p, name_len);
    name[name_len] = '\0';
    
    int task_id = get_or_create_id(name);
    if (task_id >= task_count) {
        // New task
        task_names[task_id] = strdup(name);
        task_count = task_id + 1;
        in_degree[task_id] = 0;
        adj_list[task_id].size = 0;
        adj_list[task_id].capacity = 0;
        adj_list[task_id].edges = NULL;
    }
    free(name);
    
    // Process dependencies
    char *deps_start = colon + 1;
    char *token = strtok(deps_start, " \t\r\n");
    while (token) {
        // Token is a dependency name
        int dep_id = get_or_create_id(token);
        if (dep_id >= task_count) {
            task_names[dep_id] = strdup(token);
            task_count = dep_id + 1;
            in_degree[dep_id] = 0;
            adj_list[dep_id].size = 0;
            adj_list[dep_id].capacity = 0;
            adj_list[dep_id].edges = NULL;
        }
        
        // Add edge: dep_id -> task_id (dep_id must come before task_id)
        // Check for duplicate edges? If same dep listed twice, in_degree would be incremented twice but only one edge added... 
        // Problem says "a name may appear on several lines, and its dependencies are the union".
        // It doesn't explicitly say duplicates within a line. Let's assume we should handle unique deps per task.
        // However, simplest approach: just add edge. If duplicate, in_degree gets inflated incorrectly.
        // Better: check if edge already exists. But that's O(degree). 
        // Alternative: use a set-like structure. Given constraints, let's do a simple check.
        
        bool exists = false;
        for (int i = 0; i < adj_list[dep_id].size; i++) {
            if (adj_list[dep_id].edges[i] == task_id) {
                exists = true;
                break;
            }
        }
        if (!exists) {
            add_edge(dep_id, task_id);
            in_degree[task_id]++;
        }
        
        token = strtok(NULL, " \t\r\n");
    }
}

int main() {
    char line[10000];
    
    // Initialize structures
    memset(in_degree, 0, sizeof(in_degree));
    memset(adj_list, 0, sizeof(adj_list));
    heap_init();
    
    while (fgets(line, sizeof(line), stdin)) {
        process_line(line);
    }
    
    // Collect all tasks into the heap if they have in_degree 0
    for (int i = 0; i < task_count; i++) {
        if (in_degree[i] == 0) {
            heap_push(i);
        }
    }
    
    int processed = 0;
    while (!heap_empty()) {
        int cur = heap_pop();
        printf("%s\n", task_names[cur]);
        processed++;
        
        // Reduce in-degree of neighbors
        for (int i = 0; i < adj_list[cur].size; i++) {
            int next = adj_list[cur].edges[i];
            in_degree[next]--;
            if (in_degree[next] == 0) {
                heap_push(next);
            }
        }
    }
    
    if (processed != task_count) {
        printf("CYCLE\n");
    }
    
    return 0;
}
