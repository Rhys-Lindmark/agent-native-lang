#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

#define MOD 1000000007
#define MAXN 3005
#define INF LLONG_MAX / 4

typedef struct {
    int to;
    long long weight;
} Edge;

typedef struct {
    Edge *edges;
    int count;
    int capacity;
} AdjList;

void adj_init(AdjList *adj, int initial_capacity) {
    adj->edges = malloc(initial_capacity * sizeof(Edge));
    adj->count = 0;
    adj->capacity = initial_capacity;
}

void adj_add(AdjList *adj, int to, long long weight) {
    if (adj->count >= adj->capacity) {
        adj->capacity *= 2;
        adj->edges = realloc(adj->edges, adj->capacity * sizeof(Edge));
    }
    adj->edges[adj->count].to = to;
    adj->edges[adj->count].weight = weight;
    adj->count++;
}

// Min-heap for Dijkstra
typedef struct {
    long long dist;
    int node;
} HeapNode;

typedef struct {
    HeapNode *data;
    int size;
    int capacity;
} MinHeap;

void heap_init(MinHeap *h, int capacity) {
    h->data = malloc(capacity * sizeof(HeapNode));
    h->size = 0;
    h->capacity = capacity;
}

void heap_free(MinHeap *h) {
    free(h->data);
}

void heap_push(MinHeap *h, long long dist, int node) {
    if (h->size >= h->capacity) {
        h->capacity *= 2;
        h->data = realloc(h->data, h->capacity * sizeof(HeapNode));
    }
    int i = h->size++;
    h->data[i].dist = dist;
    h->data[i].node = node;
    // Bubble up
    while (i > 0) {
        int parent = (i - 1) / 2;
        if (h->data[parent].dist <= h->data[i].dist) break;
        HeapNode tmp = h->data[parent];
        h->data[parent] = h->data[i];
        h->data[i] = tmp;
        i = parent;
    }
}

HeapNode heap_pop(MinHeap *h) {
    HeapNode top = h->data[0];
    h->size--;
    if (h->size > 0) {
        h->data[0] = h->data[h->size];
        int i = 0;
        while (1) {
            int left = 2 * i + 1;
            int right = 2 * i + 2;
            int smallest = i;
            if (left < h->size && h->data[left].dist < h->data[smallest].dist)
                smallest = left;
            if (right < h->size && h->data[right].dist < h->data[smallest].dist)
                smallest = right;
            if (smallest == i) break;
            HeapNode tmp = h->data[i];
            h->data[i] = h->data[smallest];
            h->data[smallest] = tmp;
            i = smallest;
        }
    }
    return top;
}

int main(void) {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) return 0;

    AdjList *adj = malloc(N * sizeof(AdjList));
    for (int i = 0; i < N; i++) {
        adj_init(&adj[i], 8);
    }

    for (int i = 0; i < M; i++) {
        int u, v;
        long long w;
        if (scanf("%d %d %lld", &u, &v, &w) != 3) return 0;
        u--; v--;
        adj_add(&adj[u], v, w);
    }

    int Q;
    if (scanf("%d", &Q) != 1) return 0;

    for (int q = 0; q < Q; q++) {
        int s, t;
        if (scanf("%d %d", &s, &t) != 2) return 0;
        s--; t--;

        // Dijkstra from s
        long long *dist = malloc(N * sizeof(long long));
        long long *ways = malloc(N * sizeof(long long));
        for (int i = 0; i < N; i++) {
            dist[i] = INF;
            ways[i] = 0;
        }

        MinHeap heap;
        heap_init(&heap, N + 10);
        dist[s] = 0;
        ways[s] = 1;
        heap_push(&heap, 0, s);

        while (heap.size > 0) {
            HeapNode cur = heap_pop(&heap);
            long long d = cur.dist;
            int u = cur.node;

            if (d > dist[u]) continue;

            for (int i = 0; i < adj[u].count; i++) {
                int v = adj[u].edges[i].to;
                long long w = adj[u].edges[i].weight;
                long long nd = d + w;

                if (nd < dist[v]) {
                    dist[v] = nd;
                    ways[v] = ways[u];
                    heap_push(&heap, nd, v);
                } else if (nd == dist[v]) {
                    ways[v] = (ways[v] + ways[u]) % MOD;
                }
            }
        }

        if (dist[t] == INF) {
            printf("-1 0\n");
        } else {
            printf("%lld %lld\n", dist[t], ways[t]);
        }

        free(dist);
        free(ways);
        heap_free(&heap);
    }

    for (int i = 0; i < N; i++) {
        free(adj[i].edges);
    }
    free(adj);

    return 0;
}
