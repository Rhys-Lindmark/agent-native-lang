#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

#define MOD 1000000007LL
#define INF_DIST 0x7FFFFFFFFFFFFFFFLL

typedef struct {
    int to;
    int weight;
    int next;
} Edge;

typedef struct {
    int node;
    long long dist;
} HeapNode;

typedef struct {
    HeapNode *data;
    int size;
    int capacity;
} MinHeap;

void push(MinHeap *hp, int node, long long dist) {
    if (hp->size == hp->capacity) {
        hp->capacity *= 2;
        hp->data = realloc(hp->data, sizeof(HeapNode) * hp->capacity);
    }
    int i = hp->size++;
    while (i > 0) {
        int p = (i - 1) / 2;
        if (hp->data[p].dist <= dist) break;
        hp->data[i] = hp->data[p];
        i = p;
    }
    hp->data[i].node = node;
    hp->data[i].dist = dist;
}

HeapNode pop(MinHeap *hp) {
    HeapNode res = hp->data[0];
    HeapNode last = hp->data[--hp->size];
    int i = 0;
    while (i * 2 + 1 < hp->size) {
        int a = i * 2 + 1, b = i * 2 + 2;
        if (b < hp->size && hp->data[b].dist < hp->data[a].dist) a = b;
        if (hp->data[a].dist >= last.dist) break;
        hp->data[i] = hp->data[a];
        i = a;
    }
    hp->data[i] = last;
    return res;
}

int main() {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) return 0;

    int *head = malloc(sizeof(int) * (N + 1));
    for (int i = 0; i <= N; i++) head[i] = -1;
    Edge *edges = malloc(sizeof(Edge) * M);

    for (int i = 0; i < M; i++) {
        int u, v, w;
        scanf("%d %d %d", &u, &v, &w);
        edges[i].to = v;
        edges[i].weight = w;
        edges[i].next = head[u];
        head[u] = i;
    }

    int Q;
    scanf("%d", &Q);
    long long *dist = malloc(sizeof(long long) * (N + 1));
    long long *count = malloc(sizeof(long long) * (N + 1));

    while (Q--) {
        int s, t;
        scanf("%d %d", &s, &t);

        for (int i = 1; i <= N; i++) {
            dist[i] = INF_DIST;
            count[i] = 0;
        }

        MinHeap hp = { malloc(sizeof(HeapNode) * 1024), 0, 1024 };
        dist[s] = 0;
        count[s] = 1;
        push(&hp, s, 0);

        while (hp.size > 0) {
            HeapNode curr = pop(&hp);
            int u = curr.node;
            long long d = curr.dist;

            if (d > dist[u]) continue;

            for (int i = head[u]; i != -1; i = edges[i].next) {
                int v = edges[i].to;
                long long weight = edges[i].weight;
                if (dist[u] + weight < dist[v]) {
                    dist[v] = dist[u] + weight;
                    count[v] = count[u];
                    push(&hp, v, dist[v]);
                } else if (dist[u] + weight == dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] == INF_DIST) {
            printf("-1 0\n");
        } else {
            printf("%lld %lld\n", dist[t], count[t]);
        }
        free(hp.data);
    }

    free(head);
    free(edges);
    free(dist);
    free(count);

    return 0;
}

