#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct Node {
    char *key;
    char *value;
    struct Node *prev, *next;
} Node;

typedef struct {
    Node *head, *tail;
    int size;
} List;

typedef struct HashEntry {
    char *key;
    Node *node;
    bool used;
} HashEntry;

typedef struct {
    HashEntry *entries;
    int capacity;
    int mask;
    int count;
} HashMap;

static void list_init(List *l) {
    l->head = NULL;
    l->tail = NULL;
    l->size = 0;
}

static void list_remove(List *l, Node *n) {
    if (n->prev) n->prev->next = n->next;
    else l->head = n->next;
    if (n->next) n->next->prev = n->prev;
    else l->tail = n->prev;
    l->size--;
}

static void list_push_front(List *l, Node *n) {
    n->prev = NULL;
    n->next = l->head;
    if (l->head) l->head->prev = n;
    else l->tail = n;
    l->head = n;
    l->size++;
}

static unsigned long hash_str(const char *s) {
    unsigned long h = 5381;
    while (*s) {
        h = ((h << 5) + h) ^ (unsigned char)*s++;
    }
    return h;
}

static void hashmap_init(HashMap *hm, int cap) {
    hm->capacity = cap;
    hm->mask = cap - 1;
    hm->count = 0;
    hm->entries = calloc(cap, sizeof(HashEntry));
}

static void hashmap_resize(HashMap *hm, int new_cap) {
    HashEntry *old_entries = hm->entries;
    int old_cap = hm->capacity;
    
    hm->entries = calloc(new_cap, sizeof(HashEntry));
    hm->capacity = new_cap;
    hm->mask = new_cap - 1;
    hm->count = 0;
    
    for (int i = 0; i < old_cap; i++) {
        if (old_entries[i].used) {
            // Re-insert without creating new node
            unsigned long h = hash_str(old_entries[i].key);
            int idx = h & hm->mask;
            while (hm->entries[idx].used) {
                idx = (idx + 1) & hm->mask;
            }
            hm->entries[idx].key = old_entries[i].key;
            hm->entries[idx].node = old_entries[i].node;
            hm->entries[idx].used = true;
            hm->count++;
        }
    }
    free(old_entries);
}

static Node* hashmap_get(HashMap *hm, const char *key) {
    unsigned long h = hash_str(key);
    int idx = h & hm->mask;
    while (hm->entries[idx].used) {
        if (strcmp(hm->entries[idx].key, key) == 0) {
            return hm->entries[idx].node;
        }
        idx = (idx + 1) & hm->mask;
    }
    return NULL;
}

static void hashmap_put(HashMap *hm, const char *key, Node *node) {
    if (hm->count * 2 >= hm->capacity) {
        hashmap_resize(hm, hm->capacity * 2);
    }
    
    unsigned long h = hash_str(key);
    int idx = h & hm->mask;
    while (hm->entries[idx].used) {
        if (strcmp(hm->entries[idx].key, key) == 0) {
            // Update existing entry's node pointer
            hm->entries[idx].node = node;
            return;
        }
        idx = (idx + 1) & hm->mask;
    }
    
    hm->entries[idx].key = strdup(key);
    hm->entries[idx].node = node;
    hm->entries[idx].used = true;
    hm->count++;
}

static void hashmap_delete(HashMap *hm, const char *key) {
    unsigned long h = hash_str(key);
    int idx = h & hm->mask;
    while (hm->entries[idx].used) {
        if (strcmp(hm->entries[idx].key, key) == 0) {
            free(hm->entries[idx].key);
            hm->entries[idx].used = false;
            hm->entries[idx].key = NULL;
            hm->entries[idx].node = NULL;
            hm->count--;
            
            // Rehash subsequent entries in the chain
            int next_idx = (idx + 1) & hm->mask;
            while (hm->entries[next_idx].used) {
                char *k = hm->entries[next_idx].key;
                Node *n = hm->entries[next_idx].node;
                
                // Remove from current position
                hm->entries[next_idx].used = false;
                hm->entries[next_idx].key = NULL;
                hm->entries[next_idx].node = NULL;
                hm->count--;
                
                // Re-insert
                unsigned long nh = hash_str(k);
                int ni = nh & hm->mask;
                while (hm->entries[ni].used) {
                    ni = (ni + 1) & hm->mask;
                }
                hm->entries[ni].key = k;
                hm->entries[ni].node = n;
                hm->entries[ni].used = true;
                hm->count++;
                
                next_idx = (next_idx + 1) & hm->mask;
            }
            return;
        }
        idx = (idx + 1) & hm->mask;
    }
}

static void free_node(Node *n) {
    free(n->key);
    free(n->value);
    free(n);
}

int main(void) {
    int C;
    if (scanf("%d", &C) != 1) return 0;
    
    // Initial hashmap capacity: at least 16, power of two
    int init_cap = 16;
    while (init_cap < C * 2 && init_cap < (1 << 20)) {
        init_cap <<= 1;
    }
    if (init_cap < 16) init_cap = 16;
    
    HashMap hm;
    hashmap_init(&hm, init_cap);
    
    List list;
    list_init(&list);
    
    char op[16];
    char k[4096], v[4096];
    
    while (scanf("%s", op) == 1) {
        if (strcmp(op, "GET") == 0) {
            scanf("%s", k);
            Node *n = hashmap_get(&hm, k);
            if (n) {
                printf("%s\n", n->value);
                // Move to front
                list_remove(&list, n);
                list_push_front(&list, n);
            } else {
                printf("-1\n");
            }
        } else if (strcmp(op, "PUT") == 0) {
            scanf("%s %s", k, v);
            
            if (C == 0) {
                continue;
            }
            
            Node *existing = hashmap_get(&hm, k);
            if (existing) {
                // Update value and move to front
                free(existing->value);
                existing->value = strdup(v);
                list_remove(&list, existing);
                list_push_front(&list, existing);
            } else {
                // Create new node
                Node *new_node = malloc(sizeof(Node));
                new_node->key = strdup(k);
                new_node->value = strdup(v);
                new_node->prev = NULL;
                new_node->next = NULL;
                
                hashmap_put(&hm, k, new_node);
                list_push_front(&list, new_node);
                
                // Check eviction
                if (list.size > C) {
                    Node *last = list.tail;
                    if (last) {
                        list_remove(&list, last);
                        hashmap_delete(&hm, last->key);
                        free_node(last);
                    }
                }
            }
        }
    }
    
    // Cleanup (optional but good practice)
    Node *cur = list.head;
    while (cur) {
        Node *next = cur->next;
        free_node(cur);
        cur = next;
    }
    free(hm.entries);
    
    return 0;
}
