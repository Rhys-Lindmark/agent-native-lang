#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long parent;
    long long size;
} Node;

Node *nodes;
long long n;

long long find(long long x) {
    if (x < 1 || x > n) return -1;
    if (nodes[x].parent != x) {
        nodes[x].parent = find(nodes[x].parent);
    }
    return nodes[x].parent;
}

void union_sets(long long a, long long b) {
    a = find(a);
    b = find(b);
    if (a == -1 || b == -1) return;
    if (a != b) {
        if (nodes[a].size < nodes[b].size) {
            long long tmp = a;
            a = b;
            b = tmp;
        }
        nodes[b].parent = a;
        nodes[a].size += nodes[b].size;
    }
}

int main() {
    if (scanf("%lld", &n) != 1) return 0;

    nodes = calloc(n + 1, sizeof(Node));
    if (!nodes) return 0;

    for (long long i = 1; i <= n; i++) {
        nodes[i].parent = i;
        nodes[i].size = 1;
    }

    char cmd[3];
    long long a, b;

    while (scanf("%2s", cmd) == 1) {
        if (strcmp(cmd, "U") == 0) {
            if (scanf("%lld %lld", &a, &b) != 2) {
                printf("ERR\n");
                continue;
            }
            if (a < 1 || a > n || b < 1 || b > n) {
                printf("ERR\n");
            } else {
                union_sets(a, b);
            }
        } else if (strcmp(cmd, "Q") == 0) {
            if (scanf("%lld %lld", &a, &b) != 2) {
                printf("ERR\n");
                continue;
            }
            if (a < 1 || a > n || b < 1 || b > n) {
                printf("ERR\n");
            } else {
                if (find(a) == find(b)) {
                    printf("YES\n");
                } else {
                    printf("NO\n");
                }
            }
        } else if (strcmp(cmd, "S") == 0) {
            if (scanf("%lld", &a) != 1) {
                printf("ERR\n");
                continue;
            }
            if (a < 1 || a > n) {
                printf("ERR\n");
            } else {
                long long root = find(a);
                printf("%lld\n", nodes[root].size);
            }
        } else if (strcmp(cmd, "C") == 0) {
            long long count = 0;
            for (long long i = 1; i <= n; i++) {
                if (nodes[i].parent == i) {
                    count++;
                }
            }
            printf("%lld\n", count);
        } else {
            // Unknown command, skip the rest of the line
            while (getchar() != '\n');
            printf("ERR\n");
        }

        // Clear any remaining characters in the line
        int c;
        while ((c = getchar()) != '\n' && c != EOF);
    }

    free(nodes);
    return 0;
}
