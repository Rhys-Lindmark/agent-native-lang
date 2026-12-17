#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

#define MOD 1000000007
#define MAXN 3000

typedef struct {
    int v, w;
} Edge;

typedef struct {
    Edge *edges;
    int cap;
    int cnt;
} AdjList;

int main(void) {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) return 1;

    AdjList *adj = calloc(N + 1, sizeof(AdjList));
    for (int i = 0; i < M; i++) {
        int u, v, w;
        if (scanf("%d %d %d", &u, &v, &w) != 3) {
            for (int j = 1; j <= N; j++) free(adj[j].edges);
            free(adj);
            return 1;
        }
        if (adj[u].cnt >= adj[u].cap) {
            adj[u].cap = adj[u].cap ? adj[u].cap * 2 : 4;
            adj[u].edges = realloc(adj[u].edges, adj[u].cap * sizeof(Edge));
        }
        adj[u].edges[adj[u].cnt++] = (Edge){v, w};
    }

    int Q;
    if (scanf("%d", &Q) != 1) {
        for (int i = 1; i <= N; i++) free(adj[i].edges);
        free(adj);
        return 1;
    }

    while (Q--) {
        int s, t;
        if (scanf("%d %d", &s, &t) != 2) {
            for (int i = 1; i <= N; i++) free(adj[i].edges);
            free(adj);
            return 1;
        }

        if (s == t) {
            printf("0 1\n");
            continue;
        }

        int dist[MAXN + 1];
        int count[MAXN + 1];
        for (int i = 1; i <= N; i++) {
            dist[i] = INT_MAX;
            count[i] = 0;
        }

        dist[s] = 0;
        count[s] = 1;

        // Dijkstra's algorithm
        for (int iter = 1; iter <= N; iter++) {
            int u = -1;
            for (int i = 1; i <= N; i++) {
                if (dist[i] != INT_MAX && (u == -1 || dist[i] < dist[u]))
                    u = i;
            }

            if (u == -1 || dist[u] == INT_MAX) break;
            if (u == t) break;

            for (int i = 0; i < adj[u].cnt; i++) {
                int v = adj[u].edges[i].v;
                int w = adj[u].edges[i].w;
                if (dist[u] + w < dist[v]) {
                    dist[v] = dist[u] + w;
                    count[v] = count[u];
                } else if (dist[u] + w == dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] == INT_MAX) {
            printf("-1 0\n");
        } else {
            printf("%d %d\n", dist[t], count[t]);
        }
    }

    for (int i = 1; i <= N; i++) free(adj[i].edges);
    free(adj);
    return 0;
}
