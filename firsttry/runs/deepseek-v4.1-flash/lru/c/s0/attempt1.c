#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct Node {
    char *key;
    char *value;
    struct Node *prev, *next;
} Node;

typedef struct {
    Node **buckets;
    size_t nbuckets;
    size_t count;
} HashTable;

static size_t hash_str(const char *s) {
    size_t h = 1469598103934665603ULL;
    while (*s) {
        h ^= (unsigned char)*s++;
        h *= 1099511628211ULL;
    }
    return h;
}

static HashTable *ht_create(size_t nbuckets) {
    HashTable *ht = malloc(sizeof(HashTable));
    ht->nbuckets = nbuckets;
    ht->count = 0;
    ht->buckets = calloc(nbuckets, sizeof(Node *));
    return ht;
}

static Node *ht_find(HashTable *ht, const char *key) {
    size_t idx = hash_str(key) % ht->nbuckets;
    Node *n = ht->buckets[idx];
    while (n) {
        if (strcmp(n->key, key) == 0) return n;
        n = n->next;
    }
    return NULL;
}

static void ht_insert(HashTable *ht, Node *node) {
    size_t idx = hash_str(node->key) % ht->nbuckets;
    node->next = ht->buckets[idx];
    node->prev = NULL;
    if (ht->buckets[idx]) ht->buckets[idx]->prev = node;
    ht->buckets[idx] = node;
    ht->count++;
}

static void ht_remove(HashTable *ht, Node *node) {
    size_t idx = hash_str(node->key) % ht->nbuckets;
    if (node->prev) node->prev->next = node->next;
    else ht->buckets[idx] = node->next;
    if (node->next) node->next->prev = node->prev;
    ht->count--;
}

typedef struct {
    Node *head, *tail;
    size_t size;
    size_t capacity;
    HashTable *ht;
} LRU;

static void lru_init(LRU *lru, size_t cap) {
    lru->head = lru->tail = NULL;
    lru->size = 0;
    lru->capacity = cap;
    size_t nb = cap > 0 ? cap * 2 + 1 : 1;
    if (nb < 16) nb = 16;
    lru->ht = ht_create(nb);
}

static void detach(LRU *lru, Node *n) {
    if (n->prev) n->prev->next = n->next;
    else lru->head = n->next;
    if (n->next) n->next->prev = n->prev;
    else lru->tail = n->prev;
    n->prev = n->next = NULL;
}

static void push_front(LRU *lru, Node *n) {
    n->prev = NULL;
    n->next = lru->head;
    if (lru->head) lru->head->prev = n;
    lru->head = n;
    if (!lru->tail) lru->tail = n;
}

static void free_node(Node *n) {
    free(n->key);
    free(n->value);
    free(n);
}

static void lru_get(LRU *lru, const char *key) {
    if (lru->capacity == 0) { printf("-1\n"); return; }
    Node *n = ht_find(lru->ht, key);
    if (!n) { printf("-1\n"); return; }
    printf("%s\n", n->value);
    detach(lru, n);
    push_front(lru, n);
}

static void lru_put(LRU *lru, const char *key, const char *value) {
    if (lru->capacity == 0) return;
    Node *n = ht_find(lru->ht, key);
    if (n) {
        free(n->value);
        n->value = strdup(value);
        detach(lru, n);
        push_front(lru, n);
        return;
    }
    n = malloc(sizeof(Node));
    n->key = strdup(key);
    n->value = strdup(value);
    n->prev = n->next = NULL;
    ht_insert(lru->ht, n);
    push_front(lru, n);
    lru->size++;
    if (lru->size > lru->capacity) {
        Node *victim = lru->tail;
        detach(lru, victim);
        ht_remove(lru->ht, victim);
        free_node(victim);
        lru->size--;
    }
}

int main(void) {
    char line[4096];
    if (!fgets(line, sizeof(line), stdin)) return 0;
    long cap = strtol(line, NULL, 10);
    if (cap < 0) cap = 0;
    if (cap > 100000) cap = 100000;

    LRU lru;
    lru_init(&lru, (size_t)cap);

    while (fgets(line, sizeof(line), stdin)) {
        char *p = line;
        while (*p == ' ' || *p == '\t') p++;
        if (*p == '\n' || *p == '\0') continue;
        if (strncmp(p, "GET", 3) == 0 && (p[3] == ' ' || p[3] == '\t' || p[3] == '\n')) {
            char *k = p + 3;
            while (*k == ' ' || *k == '\t') k++;
            char *end = k;
            while (*end && *end != ' ' && *end != '\t' && *end != '\n' && *end != '\r') end++;
            char saved = *end;
            *end = '\0';
            lru_get(&lru, k);
            *end = saved;
        } else if (strncmp(p, "PUT", 3) == 0 && (p[3] == ' ' || p[3] == '\t' || p[3] == '\n')) {
            char *k = p + 3;
            while (*k == ' ' || *k == '\t') k++;
            char *kend = k;
            while (*kend && *kend != ' ' && *kend != '\t' && *kend != '\n' && *kend != '\r') kend++;
            char saved = *kend;
            *kend = '\0';
            char *v = kend + 1;
            while (*v == ' ' || *v == '\t') v++;
            char *vend = v;
            while (*vend && *vend != ' ' && *vend != '\t' && *vend != '\n' && *vend != '\r') vend++;
            char saved2 = *vend;
            *vend = '\0';
            lru_put(&lru, k, v);
            *kend = saved;
            *vend = saved2;
        }
    }
    return 0;
}
