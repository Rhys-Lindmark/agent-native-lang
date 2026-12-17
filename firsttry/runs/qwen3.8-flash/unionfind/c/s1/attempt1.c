#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_N 200000
#define MAX_CMDS 300000

static int parent[MAX_N + 1];
static int size_arr[MAX_N + 1];
static int num_groups;

static void init_ds(int n) {
    for (int i = 1; i <= n; i++) {
        parent[i] = i;
        size_arr[i] = 1;
    }
    num_groups = n;
}

static int find(int x) {
    while (parent[x] != x) {
        parent[x] = parent[parent[x]]; // path compression by halving
        x = parent[x];
    }
    return x;
}

static void union_sets(int a, int b) {
    int ra = find(a);
    int rb = find(b);
    if (ra == rb) return;
    // Union by size
    if (size_arr[ra] < size_arr[rb]) {
        int tmp = ra; ra = rb; rb = tmp;
    }
    parent[rb] = ra;
    size_arr[ra] += size_arr[rb];
    num_groups--;
}

int main(void) {
    int N;
    if (scanf("%d", &N) != 1 || N < 1 || N > MAX_N) {
        return 0;
    }
    init_ds(N);

    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        // Skip empty lines
        if (line[0] == '\n' || line[0] == '\r' || line[0] == '\0') continue;
        
        // Remove trailing newline/carriage return for parsing safety
        int len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        if (len == 0) continue;

        char cmd;
        long long a_val, b_val;
        int tokens_read;

        // Try to parse based on command type
        // We'll use sscanf which is safe and simple
        if (sscanf(line, "%c %lld %lld", &cmd, &a_val, &b_val) >= 2) {
            // Could be U or Q with two operands, or S with one operand parsed as second?
            // Actually, let's check the first character explicitly.
            
            cmd = line[0];
            
            if (cmd == 'U' || cmd == 'Q') {
                // Expect: U a b or Q a b
                // Parse carefully
                int matched = sscanf(line, "U %lld %lld", &a_val, &b_val);
                if (cmd == 'Q') {
                    matched = sscanf(line, "Q %lld %lld", &a_val, &b_val);
                }
                
                if (matched != 2) {
                    printf("ERR\n");
                    continue;
                }
                
                if (a_val < 1 || a_val > N || b_val < 1 || b_val > N) {
                    printf("ERR\n");
                    continue;
                }
                
                int a = (int)a_val;
                int b = (int)b_val;
                
                if (cmd == 'U') {
                    union_sets(a, b);
                } else { // Q
                    if (find(a) == find(b)) {
                        printf("YES\n");
                    } else {
                        printf("NO\n");
                    }
                }
            } else if (cmd == 'S') {
                // Expect: S a
                int matched = sscanf(line, "S %lld", &a_val);
                if (matched != 1) {
                    printf("ERR\n");
                    continue;
                }
                if (a_val < 1 || a_val > N) {
                    printf("ERR\n");
                    continue;
                }
                int a = (int)a_val;
                printf("%d\n", size_arr[find(a)]);
            } else if (cmd == 'C') {
                // Expect just C, possibly with extra spaces but no other args that matter
                // Check if there are any non-space characters after C
                int pos = 1;
                while (pos < len && line[pos] == ' ') pos++;
                if (pos < len) {
                    // There are extra characters, might be malformed? 
                    // The problem says tokens separated by single spaces.
                    // If it's just "C" then pos should be at end.
                    // Let's assume strict format: if anything follows C except whitespace/newline removed, it's invalid?
                    // But we already stripped newlines. So if there's content, it's an error in input format.
                    // However, typical competitive programming inputs are well-formed.
                    // Let's just print group count if it starts with C and rest is empty/spaces.
                    printf("ERR\n");
                    continue;
                }
                printf("%d\n", num_groups);
            } else {
                printf("ERR\n");
            }
        } else {
             // Single token commands like C
             cmd = line[0];
             if (cmd == 'C') {
                 int pos = 1;
                 while (pos < len && line[pos] == ' ') pos++;
                 if (pos < len) {
                     printf("ERR\n");
                     continue;
                 }
                 printf("%d\n", num_groups);
             } else {
                 printf("ERR\n");
             }
        }
    }

    return 0;
}
