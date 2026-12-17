#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

typedef long long ll;

#define MOD 1000000007LL
#define INF_LL 0x3f3f3f3f3f3f3f3fLL

typedef struct {
    int to;
    int weight;
    int next;
} Edge;

typedef struct {
    ll dist;
    ll count;
} Node;

Edge edges[10005];
int head[3005];
int edge_count = 0;

void add_edge(int u, int v, int w) {
    edges[edge_count].to = v;
    edges[edge_count].weight = w;
    edges[edge_count].next = head[u];
    head[u] = edge_count++;
}

typedef struct {
    ll d;
    int u;
} HeapNode;

HeapNode heap[200005];
int heap_size = 0;

void push(ll d, int u) {
    int i = heap_size++;
    while (i > 0) {
        int p = (i - 1) / 2;
        if (heap[p].d <= d) break;
        heap[i] = heap[p];
        i = p;
    }
    heap[i].d = d;
    heap[i].u = u;
}

HeapNode pop() {
    HeapNode res = heap[0];
    HeapNode last = heap[--heap_size];
    int i = 0;
    while (i * 2 + 1 < heap_size) {
        int a = i * 2 + 1, b = i * 2 + 2;
        if (b < heap_size && heap[b].d < heap[a].d) a = b;
        if (heap[a].d >= last.d) break;
        heap[i] = heap[a];
        i = a;
    }
    heap[i] = last;
    return res;
}

ll dist[3005];
ll ways[3005];

void dijkstra(int s, int n) {
    for (int i = 1; i <= n; i++) {
        dist[i] = INF_LL;
        ways[i] = 0;
    }
    dist[s] = 0;
    ways[s] = 1;
    heap_size = 0;
    push(0, s);

    while (heap_size > 0) {
        HeapNode top = pop();
        int u = top.u;
        ll d = top.d;

        if (d > dist[u]) continue;

        for (int i = head[u]; i != -1; i = edges[i].next) {
            int v = edges[i].to;
            ll weight = edges[i].weight;
            if (dist[u] + weight < dist[v]) {
                dist[v] = dist[u] + weight;
                ways[v] = ways[u];
                push(dist[v], v);
            } else if (dist[u] + weight == dist[v]) {
                ways[v] = (ways[v] + ways[u]) % MOD;
            }
        }
    }
}

int main() {
    int n, m;
    if (scanf("%d %d", &n, &m) != 2) return 0;
    for (int i = 1; i <= n; i++) head[i] = -1;
    for (int i = 0; i < m; i++) {
        int u, v, w;
        if (scanf("%d %d %d", &u, &v, &w) != 3) break;
        add_edge(u, v, w);
    }

    int q;
    if (scanf("%d", &q) != 1) return 0;
    while (q--) {
        int s, t;
        if (scanf("%d %d", &s, &t) != 2) break;
        dijkstra(s, n);
        if (dist[t] == INF_LL) {
            printf("-1 0\n");
        } else {
            printf("%lld %lld\n", dist[t], ways[t]);
        }
    }

    return 0;
}

