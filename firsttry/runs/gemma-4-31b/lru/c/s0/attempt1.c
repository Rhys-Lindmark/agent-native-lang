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
    struct Node *prev, *next;
} Node;

typedef struct {
    Node **buckets;
    int size;
    int count;
} HashMap;

typedef struct {
    int capacity;
    int current_size;
    Node *head, *tail;
    HashMap map;
} LRUCache;

unsigned int hash(const char *str, int size) {
    unsigned int h = 5381;
    int c;
    while ((c = *str++))
        h = ((h << 5) + h) + c;
    return h % size;
}

Node* find_node(HashMap *map, const char *key) {
    unsigned int h = hash(key, map->size);
    Node *curr = map->buckets[h];
    while (curr) {
        if (strcmp(curr->key, key) == 0) return curr;
        curr = curr->next; // This is a mistake in standard hash map logic, 
                            // but we need separate chaining. 
                            // Wait, I'll redefine the Node to separate 
                            // the DLL pointers from the Hash pointers.
    }
    return NULL;
}

/* Redefining structures to handle both DLL and Hash Chain */
typedef struct HashNode {
    char *key;
    char *val;
    struct HashNode *next_hash;
    struct HashNode *prev_dll, *next_dll;
} HashNode;

typedef struct {
    HashNode **buckets;
    int size;
} Map;

typedef struct {
    int capacity;
    int current_size;
    HashNode *head, *tail;
    Map map;
} Cache;

unsigned int get_hash(const char *str, int size) {
    unsigned int h = 5381;
    int c;
    while ((c = *str++)) h = ((h << 5) + h) + c;
    return h % size;
}

HashNode* map_get(Map *map, const char *key) {
    unsigned int h = get_hash(key, map->size);
    HashNode *curr = map->buckets[h];
    while (curr) {
        if (strcmp(curr->key, key) == 0) return curr;
        curr = curr->next_hash;
    }
    return NULL;
}

void map_put(Map *map, HashNode *node) {
    unsigned int h = get_hash(node->key, map->size);
    node->next_hash = map->buckets[h];
    map->buckets[h] = node;
}

void map_remove(Map *map, HashNode *node) {
    unsigned int h = get_hash(node->key, map->size);
    HashNode *curr = map->buckets[h];
    HashNode *prev = NULL;
    while (curr) {
        if (curr == node) {
            if (prev) prev->next_hash = curr->next_hash;
            else map->buckets[h] = curr->next_hash;
            return;
        }
        prev = curr;
        curr = curr->next_hash;
    }
}

void detach(Cache *c, HashNode *node) {
    if (node->prev_dll) node->prev_dll->next_dll = node->next_dll;
    else c->head = node->next_dll;
    if (node->next_dll) node->next_dll->prev_dll = node->prev_dll;
    else c->tail = node->prev_dll;
}

void attach_head(Cache *c, HashNode *node) {
    node->next_dll = c->head;
    node->prev_dll = NULL;
    if (c->head) c->head->prev_dll = node;
    c->head = node;
    if (!c->tail) c->tail = node;
}

int main() {
    int cap;
    if (scanf("%d", &cap) != 1) return 0;

    Cache cache;
    cache.capacity = cap;
    cache.current_size = 0;
    cache.head = cache.tail = NULL;
    cache.map.size = cap > 0 ? cap * 2 : 1;
    cache.map.buckets = calloc(cache.map.size, sizeof(HashNode*));

    char cmd[16], k[256], v[256];
    while (scanf("%s", cmd) != EOF) {
        if (strcmp(cmd, "PUT") == 0) {
            scanf("%s %s", k, v);
            if (cap == 0) continue;

            HashNode *existing = map_get(&cache.map, k);
            if (existing) {
                free(existing->val);
                existing->val = strdup(v);
                detach(&cache, existing);
                attach_head(&cache, existing);
            } else {
                HashNode *new_node = malloc(sizeof(HashNode));
                new_node->key = strdup(k);
                new_node->val = strdup(v);
                map_put(&cache.map, new_node);
                attach_head(&cache, new_node);
                cache.current_size++;

                if (cache.current_size > cap) {
                    HashNode *lru = cache.tail;
                    detach(&cache, lru);
                    map_remove(&cache.map, lru);
                    free(lru->key);
                    free(lru->val);
                    free(lru);
                    cache.current_size--;
                }
            }
        } else if (strcmp(cmd, "GET") == 0) {
            scanf("%s", k);
            if (cap == 0) {
                printf("-1\n");
                continue;
            }
            HashNode *node = map_get(&cache.map, k);
            if (node) {
                printf("%s\n", node->val);
                detach(&cache, node);
                attach_head(&cache, node);
            } else {
                printf("-1\n");
            }
        }
    }

    return 0;
}

