#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>

typedef struct Node {
    char *key;
    char *value;
    struct Node *prev;
    struct Node *next;
} Node;

typedef struct {
    Node *head;
    Node *tail;
    int size;
    int capacity;
} LRUCache;

Node *create_node(const char *key, const char *value) {
    Node *node = malloc(sizeof(Node));
    if (!node) return NULL;
    node->key = strdup(key);
    node->value = strdup(value);
    node->prev = NULL;
    node->next = NULL;
    return node;
}

void free_node(Node *node) {
    if (node) {
        free(node->key);
        free(node->value);
        free(node);
    }
}

LRUCache *create_cache(int capacity) {
    LRUCache *cache = malloc(sizeof(LRUCache));
    if (!cache) return NULL;
    cache->head = NULL;
    cache->tail = NULL;
    cache->size = 0;
    cache->capacity = capacity;
    return cache;
}

void free_cache(LRUCache *cache) {
    if (!cache) return;
    Node *current = cache->head;
    while (current) {
        Node *next = current->next;
        free_node(current);
        current = next;
    }
    free(cache);
}

void move_to_front(LRUCache *cache, Node *node) {
    if (node == cache->head) return;

    if (node->prev) node->prev->next = node->next;
    if (node->next) node->next->prev = node->prev;

    if (node == cache->tail && node->prev) cache->tail = node->prev;

    node->prev = NULL;
    node->next = cache->head;
    if (cache->head) cache->head->prev = node;
    cache->head = node;

    if (!cache->tail) cache->tail = node;
}

void evict(LRUCache *cache) {
    if (!cache->tail) return;

    Node *to_remove = cache->tail;
    if (to_remove->prev) {
        to_remove->prev->next = NULL;
        cache->tail = to_remove->prev;
    } else {
        cache->head = NULL;
        cache->tail = NULL;
    }

    free_node(to_remove);
    cache->size--;
}

void put(LRUCache *cache, const char *key, const char *value) {
    if (cache->capacity <= 0) return;

    Node *existing = cache->head;
    while (existing) {
        if (strcmp(existing->key, key) == 0) {
            free(existing->value);
            existing->value = strdup(value);
            move_to_front(cache, existing);
            return;
        }
        existing = existing->next;
    }

    Node *new_node = create_node(key, value);
    if (!new_node) return;

    if (cache->size >= cache->capacity) {
        evict(cache);
    }

    new_node->next = cache->head;
    if (cache->head) {
        cache->head->prev = new_node;
    }
    cache->head = new_node;
    if (!cache->tail) {
        cache->tail = new_node;
    }
    cache->size++;
}

const char *get(LRUCache *cache, const char *key) {
    Node *current = cache->head;
    while (current) {
        if (strcmp(current->key, key) == 0) {
            move_to_front(cache, current);
            return current->value;
        }
        current = current->next;
    }
    return "-1";
}

int main(void) {
    int capacity;
    if (scanf("%d", &capacity) != 1) {
        return 0;
    }

    LRUCache *cache = create_cache(capacity);
    if (!cache) {
        fprintf(stderr, "ERR\n");
        return 0;
    }

    char *line = NULL;
    size_t len = 0;
    ssize_t read;

    while ((read = getline(&line, &len, stdin)) != -1) {
        if (line[read - 1] == '\n') line[read - 1] = '\0';

        if (strncmp(line, "GET ", 4) == 0) {
            const char *key = line + 4;
            const char *value = get(cache, key);
            printf("%s\n", value);
        } else if (strncmp(line, "PUT ", 4) == 0) {
            char *space = strchr(line + 4, ' ');
            if (!space) continue;
            *space = '\0';
            const char *key = line + 4;
            const char *value = space + 1;
            put(cache, key, value);
        }
    }

    free(line);
    free_cache(cache);
    return 0;
}
