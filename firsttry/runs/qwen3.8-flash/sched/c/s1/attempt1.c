#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct Task {
    char *name;
    long long priority;
    long long eligible_seq;
    bool active;
    struct Task *next;
} Task;

// Simple hash map for name -> Task*
#define HASH_SIZE 8192

typedef struct HashEntry {
    char *key;
    Task *value;
    struct HashEntry *next;
} HashEntry;

static HashEntry *hash_table[HASH_SIZE];

static unsigned int hash_str(const char *s) {
    unsigned int h = 5381;
    while (*s) {
        h = ((h << 5) + h) ^ (unsigned char)*s++;
    }
    return h % HASH_SIZE;
}

static void hash_insert(const char *key, Task *val) {
    unsigned int idx = hash_str(key);
    // Check if exists first to avoid duplicates in case of bug, but ADD checks before insert
    HashEntry *e = hash_table[idx];
    while (e) {
        if (strcmp(e->key, key) == 0) {
            e->value = val;
            return;
        }
        e = e->next;
    }
    HashEntry *new_e = malloc(sizeof(HashEntry));
    new_e->key = strdup(key);
    new_e->value = val;
    new_e->next = hash_table[idx];
    hash_table[idx] = new_e;
}

static Task *hash_lookup(const char *key) {
    unsigned int idx = hash_str(key);
    HashEntry *e = hash_table[idx];
    while (e) {
        if (strcmp(e->key, key) == 0) {
            return e->value;
        }
        e = e->next;
    }
    return NULL;
}

static void hash_remove(const char *key) {
    unsigned int idx = hash_str(key);
    HashEntry **pp = &hash_table[idx];
    while (*pp) {
        if (strcmp((*pp)->key, key) == 0) {
            HashEntry *to_free = *pp;
            *pp = to_free->next;
            free(to_free->key);
            free(to_free);
            return;
        }
        pp = &(*pp)->next;
    }
}

// Global state
static Task *head = NULL;
static long long global_seq = 0;
static int waiting_count = 0;

static void add_task(const char *name, long long p) {
    Task *t = hash_lookup(name);
    if (t && t->active) {
        printf("ERR\n");
        return;
    }
    
    // If there was an inactive task with same name, we reuse or replace?
    // The problem says "A name that has been RUN may be ADDed again."
    // So if found and not active, it's a stale entry. We should clean up or overwrite.
    // Since hash_map maps name->Task*, and Task is linked list node.
    // If t exists but !active, it's still in the list? No, when RUN removes, we unlink from list and set active=false.
    // But we don't remove from hash map immediately because we might want to keep history? 
    // Actually, if we ADD again, we need a new Task object or reset the old one.
    // Let's just create a new Task and update hash map. The old one is already unlinked from list.
    // Wait, if old one is unlinked from list, it's orphaned memory unless we free it.
    // Let's ensure we free the old inactive task if present.
    
    if (t) {
        // It must be inactive since we checked above.
        // Remove from hash map and free memory
        hash_remove(name);
        // t is not in list anymore, safe to free
        free(t->name);
        free(t);
    }
    
    Task *nt = malloc(sizeof(Task));
    nt->name = strdup(name);
    nt->priority = p;
    nt->eligible_seq = ++global_seq;
    nt->active = true;
    nt->next = head;
    head = nt;
    hash_insert(name, nt);
    waiting_count++;
    printf("OK\n");
}

static Task *find_best() {
    Task *best = NULL;
    for (Task *cur = head; cur; cur = cur->next) {
        if (!cur->active) continue;
        if (!best) {
            best = cur;
        } else {
            if (cur->priority > best->priority) {
                best = cur;
            } else if (cur->priority == best->priority) {
                if (cur->eligible_seq < best->eligible_seq) {
                    best = cur;
                }
            }
        }
    }
    return best;
}

static void run_task() {
    Task *best = find_best();
    if (!best) {
        printf("IDLE\n");
        return;
    }
    
    // Print name
    printf("%s\n", best->name);
    
    // Remove from linked list
    Task **pp = &head;
    while (*pp) {
        if (*pp == best) {
            *pp = best->next;
            break;
        }
        pp = &(*pp)->next;
    }
    
    best->active = false;
    waiting_count--;
    
    // Keep in hash map as inactive so we know it existed? 
    // Or remove from hash map? 
    // Problem: "ADD ... ERR if a task with that name is already waiting".
    // If we leave it in hash map as inactive, hash_lookup returns non-NULL, we check active flag.
    // This works.
}

static void peek_task() {
    Task *best = find_best();
    if (!best) {
        printf("IDLE\n");
    } else {
        printf("%s\n", best->name);
    }
}

static void boost_task(const char *name, long long d) {
    Task *t = hash_lookup(name);
    if (!t || !t->active) {
        printf("ERR\n");
        return;
    }
    t->priority += d;
    t->eligible_seq = ++global_seq;
    printf("OK\n");
}

int main(void) {
    char line[4096];
    while (fgets(line, sizeof(line), stdin)) {
        // Skip empty lines
        size_t len = strlen(line);
        if (len == 0) continue;
        if (line[len-1] == '\n') line[--len] = '\0';
        if (len == 0) continue;
        
        char cmd[16];
        char arg1[256];
        char arg2[256];
        
        // Parse command
        // Tokens separated by single spaces
        
        // Try parsing based on first word
        if (sscanf(line, "%15s", cmd) != 1) continue;
        
        if (strcmp(cmd, "ADD") == 0) {
            if (sscanf(line, "%*s %255s %255s", arg1, arg2) == 2) {
                long long p = atoll(arg2);
                add_task(arg1, p);
            }
        } else if (strcmp(cmd, "RUN") == 0) {
            run_task();
        } else if (strcmp(cmd, "PEEK") == 0) {
            peek_task();
        } else if (strcmp(cmd, "BOOST") == 0) {
            if (sscanf(line, "%*s %255s %255s", arg1, arg2) == 2) {
                long long d = atoll(arg2);
                boost_task(arg1, d);
            }
        } else if (strcmp(cmd, "COUNT") == 0) {
            printf("%d\n", waiting_count);
        }
    }
    
    // Cleanup optional, but good practice
    // Free all tasks in list
    Task *cur = head;
    while (cur) {
        Task *next = cur->next;
        free(cur->name);
        free(cur);
        cur = next;
    }
    // Note: Inactive tasks are not in list, they are only in hash map.
    // We didn't free them explicitly upon removal from list, just marked inactive.
    // They remain in hash map. At exit, OS cleans up.
    
    return 0;
}
