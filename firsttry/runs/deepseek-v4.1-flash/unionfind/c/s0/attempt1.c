#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int *parent;
static int *sz;

static int find(int x) {
    while (parent[x] != x) {
        parent[x] = parent[parent[x]];
        x = parent[x];
    }
    return x;
}

static void unite(int a, int b) {
    int ra = find(a), rb = find(b);
    if (ra == rb) return;
    if (sz[ra] < sz[rb]) { int t = ra; ra = rb; rb = t; }
    parent[rb] = ra;
    sz[ra] += sz[rb];
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1) return 0;

    parent = malloc((size_t)(n + 1) * sizeof(int));
    sz = malloc((size_t)(n + 1) * sizeof(int));
    for (int i = 1; i <= n; i++) { parent[i] = i; sz[i] = 1; }
    long long groups = n;

    char line[256];
    /* consume rest of first line */
    int c;
    while ((c = getchar()) != '\n' && c != EOF) {}

    while (fgets(line, sizeof line, stdin)) {
        /* skip empty lines (only whitespace/newline) */
        char *p = line;
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (*p == '\0') continue;

        char cmd = *p;
        if (cmd == 'C') {
            printf("%lld\n", groups);
        } else if (cmd == 'S') {
            long long a;
            if (sscanf(p + 1, "%lld", &a) != 1) { printf("ERR\n"); continue; }
            if (a < 1 || a > n) { printf("ERR\n"); continue; }
            printf("%d\n", sz[find((int)a)]);
        } else if (cmd == 'U') {
            long long a, b;
            if (sscanf(p + 1, "%lld %lld", &a, &b) != 2) { printf("ERR\n"); continue; }
            if (a < 1 || a > n || b < 1 || b > n) { printf("ERR\n"); continue; }
            int ra = find((int)a), rb = find((int)b);
            if (ra != rb) { unite(ra, rb); groups--; }
        } else if (cmd == 'Q') {
            long long a, b;
            if (sscanf(p + 1, "%lld %lld", &a, &b) != 2) { printf("ERR\n"); continue; }
            if (a < 1 || a > n || b < 1 || b > n) { printf("ERR\n"); continue; }
            printf("%s\n", find((int)a) == find((int)b) ? "YES" : "NO");
        } else {
            printf("ERR\n");
        }
    }

    free(parent);
    free(sz);
    return 0;
}
