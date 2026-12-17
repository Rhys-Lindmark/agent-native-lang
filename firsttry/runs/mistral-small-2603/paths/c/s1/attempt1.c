#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

#define MOD 1000000007
#define MAXN 3000

typedef struct {
    int u, v, w;
} Edge;

typedef struct {
    int to, weight;
} ListEdge;

int cmp_edges(const void *a, const void *b) {
    Edge *ea = (Edge *)a;
    Edge *eb = (Edge *)b;
    if (ea->u != eb->u) return ea->u - eb->u;
    if (ea->v != eb->v) return ea->v - eb->v;
    return ea->w - eb->w;
}

int main(void) {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) return 1;

    Edge *edges = malloc(M * sizeof(Edge));
    for (int i = 0; i < M; i++) {
        if (scanf("%d %d %d", &edges[i].u, &edges[i].v, &edges[i].w) != 3) {
            free(edges);
            return 1;
        }
    }

    qsort(edges, M, sizeof(Edge), cmp_edges);

    int Q;
    if (scanf("%d", &Q) != 1) {
        free(edges);
        return 1;
    }

    // Preprocess for each node: list of outgoing edges
    ListEdge *adj[MAXN + 1] = {0};
    int *adj_count = calloc(N + 1, sizeof(int));
    int *adj_cap = calloc(N + 1, sizeof(int));

    for (int i = 0; i < M; ) {
        int j = i;
        while (j < M && edges[j].u == edges[i].u) j++;
        int cnt = j - i;
        adj_cap[edges[i].u] = cnt;
        adj[edges[i].u] = realloc(adj[edges[i].u], cnt * sizeof(ListEdge));
        for (int k = 0; k < cnt; k++) {
            adj[edges[i].u][k].to = edges[i + k].v;
            adj[edges[i].u][k].weight = edges[i + k].w;
        }
        i = j;
    }

    free(edges);

    // Process queries
    while (Q--) {
        int s, t;
        if (scanf("%d %d", &s, &t) != 2) {
            for (int i = 1; i <= N; i++) free(adj[i]);
            free(adj_count);
            free(adj_cap);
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

            for (int i = 0; i < adj_cap[u]; i++) {
                int v = adj[u][i].to;
                int w = adj[u][i].weight;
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

    for (int i = 1; i <= N; i++) free(adj[i]);
    free(adj_count);
    free(adj_cap);
    return 0;
}
