#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct Entry {
    char *key;
    char *val;
    struct Entry *prev, *next;
} Entry;

typedef struct {
    Entry *head, *tail; // head = most recently used, tail = least recently used
    int size;
    int cap;
} LRU;

static Entry *find_entry(LRU *lru, const char *key) {
    Entry *e = lru->head;
    while (e) {
        if (strcmp(e->key, key) == 0) return e;
        e = e->next;
    }
    return NULL;
}

static void unlink_entry(LRU *lru, Entry *e) {
    if (e->prev) e->prev->next = e->next;
    else lru->head = e->next;
    if (e->next) e->next->prev = e->prev;
    else lru->tail = e->prev;
    e->prev = e->next = NULL;
}

static void push_front(LRU *lru, Entry *e) {
    e->prev = NULL;
    e->next = lru->head;
    if (lru->head) lru->head->prev = e;
    lru->head = e;
    if (!lru->tail) lru->tail = e;
}

static void remove_entry(LRU *lru, Entry *e) {
    unlink_entry(lru, e);
    free(e->key);
    free(e->val);
    free(e);
    lru->size--;
}

static void evict_lru(LRU *lru) {
    if (lru->tail) remove_entry(lru, lru->tail);
}

static void lru_get(LRU *lru, const char *key) {
    Entry *e = find_entry(lru, key);
    if (!e) {
        printf("-1\n");
        return;
    }
    printf("%s\n", e->val);
    unlink_entry(lru, e);
    push_front(lru, e);
}

static void lru_put(LRU *lru, const char *key, const char *val) {
    if (lru->cap == 0) return;
    Entry *e = find_entry(lru, key);
    if (e) {
        char *nv = strdup(val);
        if (!nv) return;
        free(e->val);
        e->val = nv;
        unlink_entry(lru, e);
        push_front(lru, e);
        return;
    }
    e = malloc(sizeof(Entry));
    if (!e) return;
    e->key = strdup(key);
    e->val = strdup(val);
    if (!e->key || !e->val) {
        free(e->key);
        free(e->val);
        free(e);
        return;
    }
    e->prev = e->next = NULL;
    push_front(lru, e);
    lru->size++;
    while (lru->size > lru->cap) evict_lru(lru);
}

int main(void) {
    char line[4096];
    if (!fgets(line, sizeof(line), stdin)) return 0;
    int cap = atoi(line);
    if (cap < 0) cap = 0;

    LRU lru;
    lru.head = lru.tail = NULL;
    lru.size = 0;
    lru.cap = cap;

    while (fgets(line, sizeof(line), stdin)) {
        char cmd[16], k[2048], v[2048];
        int n = sscanf(line, "%15s %2047s %2047s", cmd, k, v);
        if (n < 1) continue;
        if (strcmp(cmd, "GET") == 0) {
            if (n < 2) { printf("ERR\n"); continue; }
            lru_get(&lru, k);
        } else if (strcmp(cmd, "PUT") == 0) {
            if (n < 3) { printf("ERR\n"); continue; }
            lru_put(&lru, k, v);
        } else {
            printf("ERR\n");
        }
    }

    while (lru.head) remove_entry(&lru, lru.head);
    return 0;
}
