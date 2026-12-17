#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef long long ll;

typedef struct {
    ll parent;
    ll size;
} Node;

Node* nodes = NULL;
ll num_groups = 0;

ll find(ll x) {
    if (x < 1 || x >= nodes[0].parent) return -1; // ERR case

    ll root = x;
    while (nodes[root].parent != root) {
        root = nodes[root].parent;
    }

    // Path compression
    ll curr = x;
    while (nodes[curr].parent != root) {
        ll next = nodes[curr].parent;
        nodes[curr].parent = root;
        curr = next;
    }

    return root;
}

int union_sets(ll a, ll b) {
    ll root_a = find(a);
    ll root_b = find(b);

    if (root_a == -1 || root_b == -1) return 0; // ERR case

    if (root_a == root_b) return 1;

    // Union by size
    if (nodes[root_a].size < nodes[root_b].size) {
        ll tmp = root_a;
        root_a = root_b;
        root_b = tmp;
    }

    nodes[root_b].parent = root_a;
    nodes[root_a].size += nodes[root_b].size;
    num_groups--;

    return 1;
}

int main() {
    ll N;
    if (scanf("%lld", &N) != 1) return 0;

    if (N < 1) return 0;

    nodes = calloc(N + 1, sizeof(Node));
    if (!nodes) return 0;

    // Initialize each element as its own parent with size 1
    for (ll i = 1; i <= N; i++) {
        nodes[i].parent = i;
        nodes[i].size = 1;
    }
    num_groups = N;

    char cmd[3];
    ll a, b;

    while (scanf("%2s", cmd) == 1) {
        if (strcmp(cmd, "U") == 0) {
            if (scanf("%lld %lld", &a, &b) != 2) {
                // Handle unexpected input (though problem says input is well-formed)
                printf("ERR\n");
                while (getchar() != '\n'); // Skip rest of line
                continue;
            }

            if (a < 1 || a > N || b < 1 || b > N) {
                printf("ERR\n");
            } else {
                union_sets(a, b);
            }
        } else if (strcmp(cmd, "Q") == 0) {
            if (scanf("%lld %lld", &a, &b) != 2) {
                printf("ERR\n");
                while (getchar() != '\n');
                continue;
            }

            if (a < 1 || a > N || b < 1 || b > N) {
                printf("ERR\n");
            } else {
                ll root_a = find(a);
                ll root_b = find(b);
                if (root_a == root_b) {
                    printf("YES\n");
                } else {
                    printf("NO\n");
                }
            }
        } else if (strcmp(cmd, "S") == 0) {
            if (scanf("%lld", &a) != 1) {
                printf("ERR\n");
                while (getchar() != '\n');
                continue;
            }

            if (a < 1 || a > N) {
                printf("ERR\n");
            } else {
                ll root = find(a);
                printf("%lld\n", nodes[root].size);
            }
        } else if (strcmp(cmd, "C") == 0) {
            printf("%lld\n", num_groups);
        } else {
            // Unknown command
            printf("ERR\n");
            while (getchar() != '\n');
        }
    }

    free(nodes);
    return 0;
}
