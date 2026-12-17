#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MOD 1000000007LL
#define INF 0x3f3f3f3f3f3f3f3fLL

typedef struct {
    int to;
    long long w;
    int next;
} Edge;

int main(void) {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) { printf("ERR\n"); return 0; }

    Edge *edges = (Edge *)malloc(sizeof(Edge) * (size_t)(M > 0 ? M : 1));
    int *head = (int *)malloc(sizeof(int) * (size_t)(N + 1));
    for (int i = 0; i <= N; i++) head[i] = -1;

    for (int i = 0; i < M; i++) {
        int u, v;
        long long w;
        if (scanf("%d %d %lld", &u, &v, &w) != 3) { printf("ERR\n"); return 0; }
        edges[i].to = v;
        edges[i].w = w;
        edges[i].next = head[u];
        head[u] = i;
    }

    int Q;
    if (scanf("%d", &Q) != 1) { printf("ERR\n"); return 0; }

    long long *dist = (long long *)malloc(sizeof(long long) * (size_t)(N + 1));
    long long *cnt = (long long *)malloc(sizeof(long long) * (size_t)(N + 1));
    int *visited = (int *)malloc(sizeof(int) * (size_t)(N + 1));

    for (int qi = 0; qi < Q; qi++) {
        int s, t;
        if (scanf("%d %d", &s, &t) != 2) { printf("ERR\n"); return 0; }

        for (int i = 0; i <= N; i++) {
            dist[i] = INF;
            cnt[i] = 0;
            visited[i] = 0;
        }
        dist[s] = 0;
        cnt[s] = 1;

        // Dijkstra with adjacency list, O(N^2) since N <= 3000
        for (int iter = 0; iter < N; iter++) {
            int u = -1;
            long long best = INF;
            for (int i = 1; i <= N; i++) {
                if (!visited[i] && dist[i] < best) {
                    best = dist[i];
                    u = i;
                }
            }
            if (u == -1) break;
            visited[u] = 1;
            for (int e = head[u]; e != -1; e = edges[e].next) {
                int v = edges[e].to;
                long long nd = dist[u] + edges[e].w;
                if (nd < dist[v]) {
                    dist[v] = nd;
                    cnt[v] = cnt[u];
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
    }

    free(edges);
    free(head);
    free(dist);
    free(cnt);
    free(visited);
    return 0;
}
