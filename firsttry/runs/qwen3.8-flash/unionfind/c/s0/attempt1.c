#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAX_N 200000

static int parent[MAX_N + 1];
static int size_arr[MAX_N + 1];
static int num_groups;

static void init(int n) {
    for (int i = 1; i <= n; i++) {
        parent[i] = i;
        size_arr[i] = 1;
    }
    num_groups = n;
}

static int find(int x) {
    while (parent[x] != x) {
        parent[x] = parent[parent[x]];
        x = parent[x];
    }
    return x;
}

static void unite(int a, int b) {
    int ra = find(a);
    int rb = find(b);
    if (ra == rb) return;
    if (size_arr[ra] < size_arr[rb]) {
        int tmp = ra; ra = rb; rb = tmp;
    }
    parent[rb] = ra;
    size_arr[ra] += size_arr[rb];
    num_groups--;
}

int main(void) {
    int N;
    if (scanf("%d", &N) != 1) return 0;
    init(N);

    char line[4096];
    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline if present
        size_t len = strlen(line);
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        if (len == 0) continue; // skip empty lines

        // Parse command
        // Commands: U a b, Q a b, S a, C
        char cmd;
        int64_t a, b;
        
        if (line[0] == 'C' && line[1] == '\0') {
            printf("%d\n", num_groups);
        } else if (line[0] == 'U') {
            // Expect "U a b"
            if (sscanf(line, "U %lld %lld", &a, &b) == 2) {
                if (a >= 1 && a <= N && b >= 1 && b <= N) {
                    unite((int)a, (int)b);
                } else {
                    printf("ERR\n");
                }
            } else {
                printf("ERR\n");
            }
        } else if (line[0] == 'Q') {
            // Expect "Q a b"
            if (sscanf(line, "Q %lld %lld", &a, &b) == 2) {
                if (a >= 1 && a <= N && b >= 1 && b <= N) {
                    int ra = find((int)a);
                    int rb = find((int)b);
                    printf("%s\n", ra == rb ? "YES" : "NO");
                } else {
                    printf("ERR\n");
                }
            } else {
                printf("ERR\n");
            }
        } else if (line[0] == 'S') {
            // Expect "S a"
            if (sscanf(line, "S %lld", &a) == 1) {
                if (a >= 1 && a <= N) {
                    int ra = find((int)a);
                    printf("%d\n", size_arr[ra]);
                } else {
                    printf("ERR\n");
                }
            } else {
                printf("ERR\n");
            }
        } else {
            // Unknown command or malformed
            printf("ERR\n");
        }
    }

    return 0;
}
