#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <math.h>

typedef long long ll;
#define MOD 1000000007LL
#define INF LLONG_MAX

// Min-heap for Dijkstra
typedef struct {
    ll dist;
    int node;
} HeapItem;

typedef struct {
    HeapItem *data;
    int size;
    int capacity;
} MinHeap;

MinHeap* create_heap(int cap) {
    MinHeap *h = malloc(sizeof(MinHeap));
    h->data = malloc(cap * sizeof(HeapItem));
    h->size = 0;
    h->capacity = cap;
    return h;
}

void swap(HeapItem *a, HeapItem *b) {
    HeapItem tmp = *a;
    *a = *b;
    *b = tmp;
}

void heap_push(MinHeap *h, ll dist, int node) {
    if (h->size >= h->capacity) {
        h->capacity *= 2;
        h->data = realloc(h->data, h->capacity * sizeof(HeapItem));
    }
    int i = h->size++;
    h->data[i].dist = dist;
    h->data[i].node = node;
    while (i > 0) {
        int parent = (i - 1) / 2;
        if (h->data[parent].dist <= h->data[i].dist) break;
        swap(&h->data[parent], &h->data[i]);
        i = parent;
    }
}

int heap_empty(MinHeap *h) {
    return h->size == 0;
}

HeapItem heap_pop(MinHeap *h) {
    HeapItem top = h->data[0];
    h->data[0] = h->data[h->size - 1];
    h->size--;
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
        swap(&h->data[i], &h->data[smallest]);
        i = smallest;
    }
    return top;
}

// Adjacency list
typedef struct Edge {
    int to;
    ll w;
    struct Edge *next;
} Edge;

Edge* add_edge(Edge **adj, int from, int to, ll w) {
    Edge *e = malloc(sizeof(Edge));
    e->to = to;
    e->w = w;
    e->next = adj[from];
    adj[from] = e;
    return e;
}

int main(void) {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) return 0;

    // Use 1-indexed arrays
    Edge **adj = calloc(N + 1, sizeof(Edge*));
    
    for (int i = 0; i < M; i++) {
        int u, v;
        ll w;
        scanf("%d %d %lld", &u, &v, &w);
        add_edge(adj, u, v, w);
    }

    int Q;
    scanf("%d", &Q);

    for (int qi = 0; qi < Q; qi++) {
        int s, t;
        scanf("%d %d", &s, &t);

        // Dijkstra from s
        ll *dist = malloc((N + 1) * sizeof(ll));
        ll *count = malloc((N + 1) * sizeof(ll));
        
        for (int i = 1; i <= N; i++) {
            dist[i] = INF;
            count[i] = 0;
        }
        
        dist[s] = 0;
        count[s] = 1;
        
        MinHeap *h = create_heap(1024);
        heap_push(h, 0, s);
        
        while (!heap_empty(h)) {
            HeapItem cur = heap_pop(h);
            ll d = cur.dist;
            int u = cur.node;
            
            // If we popped a stale entry, skip
            if (d > dist[u]) continue;
            
            // Early exit: once we pop t with its final distance, we can stop? 
            // No, because there might be other paths of same length that contribute to count.
            // But in standard Dijkstra with counting, when we process a node, all shortest paths
            // to it are already accounted for IF we only relax edges from nodes whose dist is finalized.
            // Actually, the standard approach: when we extract min from heap, that node's distance is final.
            // We then relax its neighbors. If neighbor's new dist equals current best, add counts.
            // If less, update dist and copy counts.
            // This works correctly.
            
            for (Edge *e = adj[u]; e; e = e->next) {
                int v = e->to;
                ll nd = d + e->w;
                
                if (nd < dist[v]) {
                    dist[v] = nd;
                    count[v] = count[u];
                    heap_push(h, nd, v);
                } else if (nd == dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }
        
        if (dist[t] == INF) {
            printf("-1 0\n");
        } else {
            printf("%lld %lld\n", dist[t], count[t]);
        }
        
        free(dist);
        free(count);
        free(h->data);
        free(h);
    }
    
    // Free adjacency list
    for (int i = 1; i <= N; i++) {
        Edge *e = adj[i];
        while (e) {
            Edge *tmp = e;
            e = e->next;
            free(tmp);
        }
    }
    free(adj);
    
    return 0;
}
