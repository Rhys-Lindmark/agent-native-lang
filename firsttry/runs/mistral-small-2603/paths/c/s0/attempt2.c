#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
#include <stdint.h>

#define MOD 1000000007
#define MAXN 3000
#define MAXM 10000

typedef struct {
    int v;
    long long w;
} Edge;

int N, M, Q;
Edge adj[MAXN + 1][MAXM];
int adj_size[MAXN + 1];
long long dist[MAXN + 1];
int count[MAXN + 1];

void add_edge(int u, int v, long long w) {
    adj[u][adj_size[u]].v = v;
    adj[u][adj_size[u]].w = w;
    adj_size[u]++;
}

void dijkstra(int s) {
    for (int i = 1; i <= N; i++) {
        dist[i] = LLONG_MAX;
        count[i] = 0;
    }
    dist[s] = 0;
    count[s] = 1;

    typedef struct {
        int v;
        long long d;
    } State;
    State heap[MAXN * 2];
    int heap_size = 0;

    heap[heap_size++] = (State){s, 0};

    while (heap_size > 0) {
        State current = heap[0];
        heap_size--;
        if (current.d != dist[current.v]) continue;

        for (int i = 0; i < adj_size[current.v]; i++) {
            Edge e = adj[current.v][i];
            long long new_dist = current.d + e.w;
            if (new_dist < dist[e.v]) {
                dist[e.v] = new_dist;
                count[e.v] = count[current.v];
                heap[heap_size++] = (State){e.v, new_dist};
            } else if (new_dist == dist[e.v]) {
                count[e.v] = (count[e.v] + count[current.v]) % MOD;
            }
        }

        int i = heap_size - 1;
        while (i > 0) {
            int parent = (i - 1) / 2;
            if (heap[parent].d > heap[i].d) {
                State tmp = heap[parent];
                heap[parent] = heap[i];
                heap[i] = tmp;
                i = parent;
            } else {
                break;
            }
        }
    }
}

int main() {
    if (scanf("%d %d", &N, &M) != 2) return 0;
    for (int i = 0; i < M; i++) {
        int u, v, w;
        scanf("%d %d %d", &u, &v, &w);
        add_edge(u, v, w);
    }

    if (scanf("%d", &Q) != 1) return 0;
    while (Q--) {
        int s, t;
        scanf("%d %d", &s, &t);
        dijkstra(s);
        if (dist[t] == LLONG_MAX) {
            printf("-1 0\n");
        } else {
            printf("%lld %d\n", dist[t], count[t]);
        }
    }

    return 0;
}
