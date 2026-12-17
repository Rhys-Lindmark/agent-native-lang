#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* LRU Cache implementation using a hash table and doubly linked list */

typedef struct Node {
    char *key;
    char *value;
    struct Node *prev;
    struct Node *next;
} Node;

typedef struct HashEntry {
    char *key;
    Node *node;
    struct HashEntry *next;
} HashEntry;

typedef struct {
    int capacity;
    int size;
    Node *head; /* most recently used */
    Node *tail; /* least recently used */
    HashEntry **table;
    int table_size;
} LRUCache;

static unsigned long hash_string(const char *str, int mod) {
    unsigned long hash = 5381;
    int c;
    while ((c = (unsigned char)*str++)) {
        hash = ((hash << 5) + hash) + c; /* hash * 33 + c */
    }
    return hash % mod;
}

static LRUCache* lru_create(int capacity) {
    LRUCache *cache = malloc(sizeof(LRUCache));
    if (!cache) return NULL;
    cache->capacity = capacity;
    cache->size = 0;
    cache->head = NULL;
    cache->tail = NULL;
    
    /* Choose a reasonable table size - use next power of 2 or just a large prime-ish number */
    /* For simplicity, let's use a fixed initial size that grows. But for this problem, 
       max keys could be up to capacity which is up to 100000. Let's use a larger table size
       to reduce collisions. A good heuristic: table_size = max(16, capacity * 2) rounded up to power of 2?
       Or just use a large constant like 200003. Let's go with dynamic sizing based on capacity.
    */
    int ts = capacity > 0 ? capacity * 4 : 16;
    if (ts < 16) ts = 16;
    /* Round up to next power of 2 for better distribution with modulo */
    int p = 1;
    while (p < ts) p <<= 1;
    cache->table_size = p;
    
    cache->table = calloc(cache->table_size, sizeof(HashEntry*));
    if (!cache->table) {
        free(cache);
        return NULL;
    }
    return cache;
}

static void lru_destroy(LRUCache *cache) {
    if (!cache) return;
    Node *cur = cache->head;
    while (cur) {
        Node *next = cur->next;
        free(cur->key);
        free(cur->value);
        free(cur);
        cur = next;
    }
    for (int i = 0; i < cache->table_size; i++) {
        HashEntry *he = cache->table[i];
        while (he) {
            HashEntry *next = he->next;
            free(he);
            he = next;
        }
    }
    free(cache->table);
    free(cache);
}

static Node* lru_find(LRUCache *cache, const char *key) {
    unsigned long idx = hash_string(key, cache->table_size);
    HashEntry *he = cache->table[idx];
    while (he) {
        if (strcmp(he->key, key) == 0) {
            return he->node;
        }
        he = he->next;
    }
    return NULL;
}

static void lru_remove_node(LRUCache *cache, Node *node) {
    if (node->prev) {
        node->prev->next = node->next;
    } else {
        cache->head = node->next;
    }
    if (node->next) {
        node->next->prev = node->prev;
    } else {
        cache->tail = node->prev;
    }
}

static void lru_add_to_head(LRUCache *cache, Node *node) {
    node->prev = NULL;
    node->next = cache->head;
    if (cache->head) {
        cache->head->prev = node;
    }
    cache->head = node;
    if (!cache->tail) {
        cache->tail = node;
    }
}

static void lru_make_recent(LRUCache *cache, Node *node) {
    if (cache->head == node) return;
    lru_remove_node(cache, node);
    lru_add_to_head(cache, node);
}

static void lru_hash_insert(LRUCache *cache, const char *key, Node *node) {
    unsigned long idx = hash_string(key, cache->table_size);
    HashEntry *he = malloc(sizeof(HashEntry));
    he->key = strdup(key);
    he->node = node;
    he->next = cache->table[idx];
    cache->table[idx] = he;
}

static void lru_hash_delete(LRUCache *cache, const char *key) {
    unsigned long idx = hash_string(key, cache->table_size);
    HashEntry **pp = &cache->table[idx];
    while (*pp) {
        if (strcmp((*pp)->key, key) == 0) {
            HashEntry *to_del = *pp;
            *pp = to_del->next;
            free(to_del->key);
            free(to_del);
            return;
        }
        pp = &(*pp)->next;
    }
}

static void lru_put(LRUCache *cache, const char *key, const char *value) {
    if (cache->capacity <= 0) return;
    
    Node *existing = lru_find(cache, key);
    if (existing) {
        /* Update value */
        free(existing->value);
        existing->value = strdup(value);
        lru_make_recent(cache, existing);
        return;
    }
    
    /* Create new node */
    Node *new_node = malloc(sizeof(Node));
    new_node->key = strdup(key);
    new_node->value = strdup(value);
    new_node->prev = NULL;
    new_node->next = NULL;
    
    /* Check if we need to evict */
    if (cache->size >= cache->capacity) {
        /* Evict tail */
        Node *lru = cache->tail;
        if (lru) {
            lru_remove_node(cache, lru);
            lru_hash_delete(cache, lru->key);
            free(lru->key);
            free(lru->value);
            free(lru);
            cache->size--;
        }
    }
    
    /* Add new node to head */
    lru_add_to_head(cache, new_node);
    lru_hash_insert(cache, key, new_node);
    cache->size++;
}

static char* lru_get(LRUCache *cache, const char *key) {
    if (cache->capacity <= 0) return NULL;
    
    Node *node = lru_find(cache, key);
    if (!node) return NULL;
    
    lru_make_recent(cache, node);
    return node->value;
}

int main(void) {
    int C;
    if (scanf("%d", &C) != 1) {
        return 0;
    }
    
    LRUCache *cache = lru_create(C);
    if (!cache) {
        fprintf(stderr, "Memory allocation failed\n");
        return 0;
    }
    
    char cmd[10];
    char k[100001]; /* Keys can be arbitrary length tokens without spaces */
    char v[100001]; /* Values too */
    
    while (scanf("%s", cmd) == 1) {
        if (strcmp(cmd, "GET") == 0) {
            if (scanf("%s", k) != 1) break;
            char *val = lru_get(cache, k);
            if (val) {
                printf("%s\n", val);
            } else {
                printf("-1\n");
            }
        } else if (strcmp(cmd, "PUT") == 0) {
            if (scanf("%s %s", k, v) != 2) break;
            lru_put(cache, k, v);
        }
    }
    
    lru_destroy(cache);
    return 0;
}
