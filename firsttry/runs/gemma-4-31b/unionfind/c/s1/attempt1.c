#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/**
 * Disjoint Set Union (DSU) implementation to handle connectivity queries.
 * Using path compression and union by size for O(alpha(N)) time complexity.
 */

typedef struct {
    int *parent;
    int *size;
    int num_groups;
} DSU;

DSU* dsu_create(int n) {
    DSU *dsu = (DSU *)malloc(sizeof(DSU));
    dsu->parent = (int *)malloc((n + 1) * sizeof(int));
    dsu->size = (int *)malloc((n + 1) * sizeof(int));
    dsu->num_groups = n;
    for (int i = 1; i <= n; i++) {
        dsu->parent[i] = i;
        dsu->size[i] = 1;
    }
    return dsu;
}

int dsu_find(DSU *dsu, int i) {
    if (dsu->parent[i] == i)
        return i;
    return dsu->parent[i] = dsu_find(dsu, dsu->parent[i]);
}

void dsu_union(DSU *dsu, int i, int j) {
    int root_i = dsu_find(dsu, i);
    int root_j = dsu_find(dsu, j);
    if (root_i != root_j) {
        // Union by size
        if (dsu->size[root_i] < dsu->size[root_j]) {
            int temp = root_i;
            root_i = root_j;
            root_j = temp;
        }
        dsu->parent[root_j] = root_i;
        dsu->size[root_i] += dsu->size[root_j];
        dsu->num_groups--;
    }
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1) return 0;

    DSU *dsu = dsu_create(n);

    char cmd[10];
    while (scanf("%s", cmd) != EOF) {
        if (cmd[0] == 'U') {
            long long a, b;
            if (scanf("%lld %lld", &a, &b) != 2) break;
            if (a < 1 || a > n || b < 1 || b > n) {
                printf("ERR\n");
            } else {
                dsu_union(dsu, (int)a, (int)b);
            }
        } else if (cmd[0] == 'Q') {
            long long a, b;
            if (scanf("%lld %lld", &a, &b) != 2) break;
            if (a < 1 || a > n || b < 1 || b > n) {
                printf("ERR\n");
            } else {
                if (dsu_find(dsu, (int)a) == dsu_find(dsu, (int)b)) {
                    printf("YES\n");
                } else {
                    printf("NO\n");
                }
            }
        } else if (cmd[0] == 'S') {
            long long a;
            if (scanf("%lld", &a) != 1) break;
            if (a < 1 || a > n) {
                printf("ERR\n");
            } else {
                int root = dsu_find(dsu, (int)a);
                printf("%d\n", dsu->size[root]);
            }
        } else if (cmd[0] == 'C') {
            printf("%d\n", dsu->num_groups);
        }
    }

    free(dsu->parent);
    free(dsu->size);
    free(dsu);

    return 0;
}
