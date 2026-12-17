#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* 
 * A simple Hash Map + Doubly Linked List implementation for LRU Cache.
 * Time Complexity: O(1) average for GET and PUT.
 * Space Complexity: O(C) where C is the capacity.
 */

typedef struct Node {
    char *key;
    char *val;
    struct Node *prev;
    struct Node *next;
} Node;

typedef struct {
    Node **buckets;
    int size;
    int count;
} HashMap;

typedef struct {
    int capacity;
    HashMap map;
    Node *head; // Most Recently Used
    Node *tail; // Least Recently Used
} LRUCache;

unsigned int hash(const char *str, int size) {
    unsigned int h = 5381;
    int c;
    while ((c = *str++))
        h = ((h << 5) + h) + c;
    return h % size;
}

Node* create_node(const char *k, const char *v) {
    Node *n = malloc(sizeof(Node));
    n->key = strdup(k);
    n->val = strdup(v);
    n->prev = n->next = NULL;
    return n;
}

void free_node(Node *n) {
    free(n->key);
    free(n->val);
    free(n);
}

void detach_node(LRUCache *cache, Node *n) {
    if (n->prev) n->prev->next = n->next;
    else cache->head = n->next;
    if (n->next) n->next->prev = n->prev;
    else cache->tail = n->prev;
    n->prev = n->next = NULL;
}

void attach_head(LRUCache *cache, Node *n) {
    n->next = cache->head;
    n->prev = NULL;
    if (cache->head) cache->head->prev = n;
    cache->head = n;
    if (!cache->tail) cache->tail = n;
}

Node* find_node(HashMap *map, const char *k) {
    unsigned int h = hash(k, map->size);
    Node *curr = map->buckets[h];
    while (curr) {
        if (strcmp(curr->key, k) == 0) return curr;
        curr = curr->next; // Note: In this specific impl, map buckets use 'next' differently
        // Wait, the Node struct is shared. I need a separate entry for the Hash Map.
    }
    return NULL;
}

/* To avoid confusion between the LRU list and Hash chain, 
   I'll use a separate Entry struct for the hash map. */

typedef struct HashEntry {
    char *key;
    Node *node;
    struct HashEntry *next;
} HashEntry;

typedef struct {
    HashEntry **buckets;
    int size;
} Map;

Map create_map(int size) {
    Map m;
    m.size = size > 0 ? size : 1;
    m.buckets = calloc(m.size, sizeof(HashEntry*));
    return m;
}

Node* map_get(Map *m, const char *k) {
    unsigned int h = hash(k, m->size);
    HashEntry *e = m->buckets[h];
    while (e) {
        if (strcmp(e->key, k) == 0) return e->node;
        e = e->next;
    }
    return NULL;
}

void map_put(Map *m, const char *k, Node *n) {
    unsigned int h = hash(k, m->size);
    HashEntry *e = m->buckets[h];
    while (e) {
        if (strcmp(e->key, k) == 0) {
            e->node = n;
            return;
        }
        e = e->next;
    }
    HashEntry *new_e = malloc(sizeof(HashEntry));
    new_e->key = strdup(k);
    new_e->node = n;
    new_e->next = m->buckets[h];
    m->buckets[h] = new_e;
}

void map_remove(Map *m, const char *k) {
    unsigned int h = hash(k, m->size);
    HashEntry *e = m->buckets[h];
    HashEntry *prev = NULL;
    while (e) {
        if (strcmp(e->key, k) == 0) {
            if (prev) prev->next = e->next;
            else m->buckets[h] = e->next;
            free(e->key);
            free(e);
            return;
        }
        prev = e;
        e = e->next;
    }
}

int main() {
    int C;
    if (scanf("%d", &C) != 1) return 0;

    Map map = create_map(C * 2 + 1);
    Node *head = NULL, *tail = NULL;
    int current_size = 0;

    char op[10], k[1024], v[1024];
    while (scanf("%s", op) == 1) {
        if (strcmp(op, "PUT") == 0) {
            scanf("%s %s", k, v);
            if (C == 0) continue;

            Node *existing = map_get(&map, k);
            if (existing) {
                free(existing->val);
                existing->val = strdup(v);
                // Move to head
                if (existing->prev) existing->prev->next = existing->next;
                else head = existing->next;
                if (existing->next) existing->next->prev = existing->prev;
                else tail = existing->prev;
                existing->next = head;
                existing->prev = NULL;
                if (head) head->prev = existing;
                head = existing;
                if (!tail) tail = existing;
            } else {
                Node *new_n = create_node(k, v);
                map_put(&map, k, new_n);
                new_n->next = head;
                new_n->prev = NULL;
                if (head) head->prev = new_n;
                head = new_n;
                if (!tail) tail = new_n;
                current_size++;

                if (current_size > C) {
                    Node *old = tail;
                    map_remove(&map, old->key);
                    if (old->prev) old->prev->next = NULL;
                    else head = NULL;
                    tail = old->prev;
                    free_node(old);
                    current_size--;
                }
            }
        } else if (strcmp(op, "GET") == 0) {
            scanf("%s", k);
            if (C == 0) {
                printf("-1\n");
                continue;
            }
            Node *n = map_get(&map, k);
            if (n) {
                printf("%s\n", n->val);
                // Move to head
                if (n->prev) n->prev->next = n->next;
                else head = n->next;
                if (n->next) n->next->prev = n->prev;
                else tail = n->prev;
                n->next = head;
                n->prev = NULL;
                if (head) head->prev = n;
                head = n;
                if (!tail) tail = n;
            } else {
                printf("-1\n");
            }
        }
    }

    return 0;
}

