#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 200005

static int parent[MAXN];
static int sz[MAXN];
static int num_groups;

static int find(int x) {
    int root = x;
    while (parent[root] != root) root = parent[root];
    while (parent[x] != root) {
        int next = parent[x];
        parent[x] = root;
        x = next;
    }
    return root;
}

static int valid(long long v, int n) {
    return v >= 1 && v <= n;
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    if (n < 1) n = 1;
    for (int i = 1; i <= n; i++) {
        parent[i] = i;
        sz[i] = 1;
    }
    num_groups = n;

    char cmd[16];
    while (scanf("%15s", cmd) == 1) {
        if (cmd[0] == 'U') {
            long long a, b;
            if (scanf("%lld %lld", &a, &b) != 2) break;
            if (!valid(a, n) || !valid(b, n)) {
                printf("ERR\n");
                continue;
            }
            int ra = find((int)a);
            int rb = find((int)b);
            if (ra != rb) {
                if (sz[ra] < sz[rb]) { int t = ra; ra = rb; rb = t; }
                parent[rb] = ra;
                sz[ra] += sz[rb];
                num_groups--;
            }
        } else if (cmd[0] == 'Q') {
            long long a, b;
            if (scanf("%lld %lld", &a, &b) != 2) break;
            if (!valid(a, n) || !valid(b, n)) {
                printf("ERR\n");
                continue;
            }
            printf("%s\n", find((int)a) == find((int)b) ? "YES" : "NO");
        } else if (cmd[0] == 'S') {
            long long a;
            if (scanf("%lld", &a) != 1) break;
            if (!valid(a, n)) {
                printf("ERR\n");
                continue;
            }
            printf("%d\n", sz[find((int)a)]);
        } else if (cmd[0] == 'C') {
            printf("%d\n", num_groups);
        }
    }
    return 0;
}
