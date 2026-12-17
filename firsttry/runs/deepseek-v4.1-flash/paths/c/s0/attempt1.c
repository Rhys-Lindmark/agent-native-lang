#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MOD 1000000007LL
#define INF 0x3f3f3f3f3f3f3f3fLL

typedef struct {
    int to;
    long long w;
} Edge;

typedef struct {
    Edge *edges;
    int count;
    int cap;
} AdjList;

static void adj_init(AdjList *a) {
    a->edges = NULL;
    a->count = 0;
    a->cap = 0;
}

static void adj_push(AdjList *a, int to, long long w) {
    if (a->count == a->cap) {
        a->cap = a->cap ? a->cap * 2 : 4;
        a->edges = (Edge *)realloc(a->edges, (size_t)a->cap * sizeof(Edge));
    }
    a->edges[a->count].to = to;
    a->edges[a->count].w = w;
    a->count++;
}

/* Binary heap for Dijkstra */
typedef struct {
    long long dist;
    int node;
} HeapItem;

typedef struct {
    HeapItem *items;
    int size;
    int cap;
} Heap;

static void heap_init(Heap *h) {
    h->items = NULL;
    h->size = 0;
    h->cap = 0;
}

static void heap_push(Heap *h, long long d, int n) {
    if (h->size == h->cap) {
        h->cap = h->cap ? h->cap * 2 : 16;
        h->items = (HeapItem *)realloc(h->items, (size_t)h->cap * sizeof(HeapItem));
    }
    int i = h->size++;
    h->items[i].dist = d;
    h->items[i].node = n;
    while (i > 0) {
        int p = (i - 1) / 2;
        if (h->items[p].dist <= h->items[i].dist) break;
        HeapItem tmp = h->items[p];
        h->items[p] = h->items[i];
        h->items[i] = tmp;
        i = p;
    }
}

static HeapItem heap_pop(Heap *h) {
    HeapItem top = h->items[0];
    h->size--;
    if (h->size > 0) {
        h->items[0] = h->items[h->size];
        int i = 0;
        for (;;) {
            int l = 2 * i + 1, r = 2 * i + 2, m = i;
            if (l < h->size && h->items[l].dist < h->items[m].dist) m = l;
            if (r < h->size && h->items[r].dist < h->items[m].dist) m = r;
            if (m == i) break;
            HeapItem tmp = h->items[m];
            h->items[m] = h->items[i];
            h->items[i] = tmp;
            i = m;
        }
    }
    return top;
}

int main(void) {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) return 0;

    AdjList *adj = (AdjList *)calloc((size_t)(N + 1), sizeof(AdjList));
    for (int i = 0; i <= N; i++) adj_init(&adj[i]);

    for (int i = 0; i < M; i++) {
        int u, v;
        long long w;
        if (scanf("%d %d %lld", &u, &v, &w) != 3) return 0;
        adj_push(&adj[u], v, w);
    }

    int Q;
    if (scanf("%d", &Q) != 1) return 0;

    long long *dist = (long long *)malloc((size_t)(N + 1) * sizeof(long long));
    long long *cnt = (long long *)malloc((size_t)(N + 1) * sizeof(long long));
    int *done = (int *)malloc((size_t)(N + 1) * sizeof(int));
    Heap heap;

    for (int q = 0; q < Q; q++) {
        int s, t;
        if (scanf("%d %d", &s, &t) != 2) return 0;

        for (int i = 1; i <= N; i++) {
            dist[i] = INF;
            cnt[i] = 0;
            done[i] = 0;
        }

        heap_init(&heap);
        dist[s] = 0;
        cnt[s] = 1;
        heap_push(&heap, 0, s);

        while (heap.size > 0) {
            HeapItem it = heap_pop(&heap);
            int u = it.node;
            if (done[u]) continue;
            if (it.dist != dist[u]) continue;
            done[u] = 1;

            for (int e = 0; e < adj[u].count; e++) {
                int v = adj[u].edges[e].to;
                long long nd = dist[u] + adj[u].edges[e].w;
                if (nd < dist[v]) {
                    dist[v] = nd;
                    cnt[v] = cnt[u];
                    heap_push(&heap, nd, v);
                } else if (nd == dist[v]) {
                    cnt[v] = (cnt[v] + cnt[u]) % MOD;
                }
            }
        }

        if (dist[t] == INF) {
            printf("-1 0\n");
        } else {
            printf("%lld %lld\n", dist[t], cnt[t] % MOD);
        }

        free(heap.items);
    }

    for (int i = 0; i <= N; i++) free(adj[i].edges);
    free(adj);
    free(dist);
    free(cnt);
    free(done);

    return 0;
}
