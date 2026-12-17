#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct {
    char *name;
    long long priority;
    long long seq; /* eligibility sequence number */
} Task;

static Task *tasks = NULL;
static int task_count = 0;
static int task_capacity = 0;
static long long global_seq = 0;

/* Hash table for name -> index in tasks array (or -1 if not found) */
/* We'll use a simple linear probing hash map or just search since max 20000 commands.
   For simplicity and correctness, we can do linear search for name lookup since N <= 20000.
   O(N) per operation is fine for 20000 operations (4e8 worst case might be tight but likely OK with -O2).
   Let's stick to linear search for simplicity unless performance is an issue. 
   Actually, 20000^2 = 400 million comparisons, which might be slow in C if each comparison is strcmp.
   Better to implement a basic hash table or keep names sorted? No, names are arbitrary.
   Let's implement a simple open-addressing hash map for name->index.
*/

#define HASH_SIZE 65536
static int *hash_indices = NULL; /* stores index into tasks array + 1, 0 means empty */
static bool *hash_used = NULL;

static unsigned long long hash_str(const char *s) {
    unsigned long long h = 5381;
    while (*s) {
        h = ((h << 5) + h) ^ (unsigned char)*s++;
    }
    return h;
}

static void init_hash() {
    hash_indices = calloc(HASH_SIZE, sizeof(int));
    hash_used = calloc(HASH_SIZE, sizeof(bool));
}

static int find_task_index(const char *name) {
    if (!hash_used) return -1;
    unsigned long long h = hash_str(name);
    size_t idx = h % HASH_SIZE;
    for (int i = 0; i < HASH_SIZE; i++) {
        size_t pos = (idx + i) % HASH_SIZE;
        if (!hash_used[pos]) return -1;
        int t_idx = hash_indices[pos] - 1;
        if (t_idx >= 0 && t_idx < task_count && tasks[t_idx].name != NULL) {
            if (strcmp(tasks[t_idx].name, name) == 0) {
                return t_idx;
            }
        }
    }
    return -1;
}

static void insert_hash(const char *name, int t_idx) {
    if (!hash_used) return;
    unsigned long long h = hash_str(name);
    size_t idx = h % HASH_SIZE;
    for (int i = 0; i < HASH_SIZE; i++) {
        size_t pos = (idx + i) % HASH_SIZE;
        if (!hash_used[pos]) {
            hash_used[pos] = true;
            hash_indices[pos] = t_idx + 1;
            return;
        }
    }
    /* Should not happen if load factor is low */
}

static void remove_hash(const char *name) {
    if (!hash_used) return;
    unsigned long long h = hash_str(name);
    size_t idx = h % HASH_SIZE;
    for (int i = 0; i < HASH_SIZE; i++) {
        size_t pos = (idx + i) % HASH_SIZE;
        if (!hash_used[pos]) return;
        int t_idx = hash_indices[pos] - 1;
        if (t_idx >= 0 && t_idx < task_count && tasks[t_idx].name != NULL) {
            if (strcmp(tasks[t_idx].name, name) == 0) {
                /* Mark as deleted by setting used to false? Open addressing deletion is tricky.
                   We need tombstones or rehashing. 
                   Simpler: Since we're removing from the end of the array usually (swap with last),
                   indices change. This makes maintaining a static hash-to-index mapping hard when swapping.
                   
                   Alternative approach: Don't swap-remove. Use a linked list or dynamic array where removal
                   is O(N) shifting. With N=20000, O(N) shift is fine.
                   And for lookup, we can still use hash to find the node pointer directly instead of index.
                */
                
                /* Let's rethink data structure. 
                   If we use dynamic array and shift on remove, indices remain stable for existing elements except those after removed one.
                   But hash maps to index. If we shift, all indices after removed change. Updating hash map for all shifted items is O(N).
                   Total O(N^2) again.
                   
                   Better: Store pointers in hash map.
                */
                break;
            }
        }
    }
}

/* Revised Plan:
   - Keep tasks in a dynamic array `tasks`.
   - Each task has name, priority, seq.
   - To find a task by name quickly, maintain a hash map from string to *pointer* to task.
   - When removing a task, we need to remove it from the array. 
     Option A: Swap with last element. Then update hash map for the swapped element. Remove from hash map for removed element.
     Option B: Shift elements down. Update nothing in hash map if it stores pointers? No, if we store pointers, shifting doesn't invalidate pointers. 
       But if we store pointers, we don't care about indices.
       However, if we use Option B (shift), we don't need to update any other entries' locations because they didn't move relative to themselves? 
       Wait, if we store pointers in hash map, and we shift the array, the pointers stored in hash map remain valid because the objects themselves haven't moved memory-wise? 
       No, if we shift elements in the array `tasks`, the memory location of each task object changes! 
       So storing pointers to array elements is invalid if we shift.
       
   Let's go with Option A: Swap with last.
   - Array `tasks` holds structs.
   - Hash map stores index into `tasks`.
   - When removing task at index `i`:
     1. Get name of task at `i`.
     2. Find its slot in hash map and mark unused (or handle collision properly).
     3. Move last task (`task_count-1`) to position `i`.
     4. Update hash map entry for the moved task to point to `i`.
     5. Decrement `task_count`.
     
   Handling hash map deletion with open addressing:
   Standard open addressing requires tombstones or backward-shift deletion.
   Given constraints, let's use a simpler approach: 
   Just linear search for ADD/BOOST/RUN/PEEK? 
   Max 20000 commands. 
   Worst case: 10000 ADDs, then 10000 RUNs.
   Each RUN needs to find max priority among up to 10000 items. O(N) scan.
   Each ADD checks for duplicate name. O(N) scan.
   Total ops ~ 20000 * 10000 / 2 = 100 million string comparisons? 
   strcmp on short strings is fast. 100M might take < 1 sec in optimized C.
   Let's try the simple O(N) approach first. It's much less bug-prone.
   
   Data Structure:
   - Dynamic array of Tasks.
   - To find by name: iterate through array.
   - To find max priority: iterate through array.
   
   Operations:
   - ADD: Check if name exists (iterate). If yes, ERR. Else, append. Print OK.
   - RUN: Find index of task with highest priority. Tie-breaker: smallest seq. 
     If multiple have same priority and same seq? Seq is unique per "eligibility event".
     Wait, "among equal priorities the one that became eligible earliest wins".
     Eligibility time is tracked by `seq`.
     Initial ADD assigns current `global_seq++`.
     BOOST assigns new `global_seq++`.
     So we compare `(priority, -seq)` effectively. Higher priority wins. Lower seq wins.
     Iterate to find best candidate. Remove it (swap with last). Print name.
   - PEEK: Same as RUN but don't remove.
   - BOOST: Find task by name. If not found, ERR. Else, add d to priority, set seq = global_seq++. Print OK.
   - COUNT: Print task_count.
   
   This is O(N) per command. N <= 20000. Total steps <= 400 million.
   With -O2, this should pass easily within typical time limits (usually 1-2 seconds for 10^8 ops).
   String comparisons are the bottleneck. Names are likely short.
   
   Let's implement this simple version.
*/

static void ensure_capacity(int needed) {
    if (needed > task_capacity) {
        int new_cap = task_capacity ? task_capacity * 2 : 16;
        while (new_cap < needed) new_cap *= 2;
        tasks = realloc(tasks, new_cap * sizeof(Task));
        if (!tasks) { fprintf(stderr, "OOM\n"); exit(1); }
        task_capacity = new_cap;
    }
}

static int find_by_name(const char *name) {
    for (int i = 0; i < task_count; i++) {
        if (strcmp(tasks[i].name, name) == 0) {
            return i;
        }
    }
    return -1;
}

static void remove_at(int idx) {
    free(tasks[idx].name);
    if (idx < task_count - 1) {
        tasks[idx] = tasks[task_count - 1];
    }
    task_count--;
}

int main(void) {
    char line[1024];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Skip empty lines */
        if (line[0] == '\n' || line[0] == '\r' || line[0] == '\0') continue;
        
        /* Tokenize manually to avoid strtok issues if needed, but sscanf is easier */
        char cmd[20];
        char name[256];
        long long val;
        
        /* Parse command */
        if (sscanf(line, "%s", cmd) != 1) continue;
        
        if (strcmp(cmd, "ADD") == 0) {
            if (sscanf(line, "%*s %s %lld", name, &val) != 2) continue;
            
            if (find_by_name(name) != -1) {
                printf("ERR\n");
            } else {
                ensure_capacity(task_count + 1);
                tasks[task_count].name = strdup(name);
                tasks[task_count].priority = val;
                tasks[task_count].seq = global_seq++;
                task_count++;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "RUN") == 0) {
            if (task_count == 0) {
                printf("IDLE\n");
            } else {
                int best_idx = 0;
                for (int i = 1; i < task_count; i++) {
                    if (tasks[i].priority > tasks[best_idx].priority) {
                        best_idx = i;
                    } else if (tasks[i].priority == tasks[best_idx].priority) {
                        if (tasks[i].seq < tasks[best_idx].seq) {
                            best_idx = i;
                        }
                    }
                }
                printf("%s\n", tasks[best_idx].name);
                remove_at(best_idx);
            }
        } else if (strcmp(cmd, "PEEK") == 0) {
            if (task_count == 0) {
                printf("IDLE\n");
            } else {
                int best_idx = 0;
                for (int i = 1; i < task_count; i++) {
                    if (tasks[i].priority > tasks[best_idx].priority) {
                        best_idx = i;
                    } else if (tasks[i].priority == tasks[best_idx].priority) {
                        if (tasks[i].seq < tasks[best_idx].seq) {
                            best_idx = i;
                        }
                    }
                }
                printf("%s\n", tasks[best_idx].name);
            }
        } else if (strcmp(cmd, "BOOST") == 0) {
            if (sscanf(line, "%*s %s %lld", name, &val) != 2) continue;
            
            int idx = find_by_name(name);
            if (idx == -1) {
                printf("ERR\n");
            } else {
                tasks[idx].priority += val;
                tasks[idx].seq = global_seq++;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "COUNT") == 0) {
            printf("%d\n", task_count);
        }
    }
    
    /* Cleanup */
    for (int i = 0; i < task_count; i++) {
        free(tasks[i].name);
    }
    free(tasks);
    
    return 0;
}
