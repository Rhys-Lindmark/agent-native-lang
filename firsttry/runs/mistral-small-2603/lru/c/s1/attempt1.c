#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct CacheEntry {
    char *key;
    char *value;
    struct CacheEntry *prev;
    struct CacheEntry *next;
} CacheEntry;

typedef struct {
    CacheEntry *head;
    CacheEntry *tail;
    int size;
    int capacity;
} LRUCache;

void freeCacheEntry(CacheEntry *entry) {
    if (entry) {
        free(entry->key);
        free(entry->value);
        free(entry);
    }
}

LRUCache* createCache(int capacity) {
    LRUCache *cache = malloc(sizeof(LRUCache));
    if (!cache) return NULL;

    cache->head = NULL;
    cache->tail = NULL;
    cache->size = 0;
    cache->capacity = capacity;

    return cache;
}

void freeCache(LRUCache *cache) {
    if (!cache) return;

    CacheEntry *current = cache->head;
    while (current) {
        CacheEntry *next = current->next;
        freeCacheEntry(current);
        current = next;
    }

    free(cache);
}

void moveToFront(LRUCache *cache, CacheEntry *entry) {
    if (entry == cache->head) return;

    if (entry == cache->tail) {
        cache->tail = entry->prev;
        cache->tail->next = NULL;
    } else {
        entry->prev->next = entry->next;
        entry->next->prev = entry->prev;
    }

    entry->prev = NULL;
    entry->next = cache->head;
    cache->head->prev = entry;
    cache->head = entry;
}

void evictLRU(LRUCache *cache) {
    if (!cache->tail) return;

    CacheEntry *lru = cache->tail;
    if (cache->head == cache->tail) {
        cache->head = NULL;
        cache->tail = NULL;
    } else {
        cache->tail = lru->prev;
        cache->tail->next = NULL;
    }

    freeCacheEntry(lru);
    cache->size--;
}

bool put(LRUCache *cache, const char *key, const char *value) {
    if (cache->capacity == 0) return false;

    CacheEntry *entry = cache->head;
    while (entry) {
        if (strcmp(entry->key, key) == 0) {
            free(entry->value);
            entry->value = strdup(value);
            moveToFront(cache, entry);
            return true;
        }
        entry = entry->next;
    }

    if (cache->size >= cache->capacity) {
        evictLRU(cache);
    }

    CacheEntry *newEntry = malloc(sizeof(CacheEntry));
    if (!newEntry) return false;

    newEntry->key = strdup(key);
    newEntry->value = strdup(value);
    newEntry->prev = NULL;
    newEntry->next = cache->head;

    if (cache->head) {
        cache->head->prev = newEntry;
    }
    cache->head = newEntry;

    if (!cache->tail) {
        cache->tail = newEntry;
    }

    cache->size++;
    return true;
}

const char* get(LRUCache *cache, const char *key) {
    CacheEntry *entry = cache->head;
    while (entry) {
        if (strcmp(entry->key, key) == 0) {
            moveToFront(cache, entry);
            return entry->value;
        }
        entry = entry->next;
    }
    return NULL;
}

int main() {
    int capacity;
    if (scanf("%d", &capacity) != 1) {
        fprintf(stderr, "ERR\n");
        return 0;
    }

    LRUCache *cache = createCache(capacity);
    if (!cache) {
        fprintf(stderr, "ERR\n");
        return 0;
    }

    char command[16];
    while (scanf("%15s", command) == 1) {
        if (strcmp(command, "GET") == 0) {
            char key[256];
            if (scanf("%255s", key) != 1) {
                fprintf(stderr, "ERR\n");
                continue;
            }
            const char *value = get(cache, key);
            if (value) {
                printf("%s\n", value);
            } else {
                printf("-1\n");
            }
        } else if (strcmp(command, "PUT") == 0) {
            char key[256];
            char value[256];
            if (scanf("%255s %255s", key, value) != 2) {
                fprintf(stderr, "ERR\n");
                continue;
            }
            put(cache, key, value);
        } else {
            fprintf(stderr, "ERR\n");
        }
    }

    freeCache(cache);
    return 0;
}
