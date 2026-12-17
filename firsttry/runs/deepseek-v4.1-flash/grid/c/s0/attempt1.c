#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    int R, C;
    if (scanf("%d %d", &R, &C) != 2) {
        printf("ERR\n");
        return 0;
    }
    // consume rest of the first line
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF) { }

    if (R < 1 || C < 1 || R > 300 || C > 300) {
        printf("ERR\n");
        return 0;
    }

    // We'll read lines. Need to handle possible missing newline at end.
    // Allocate grid as R x C.
    char *grid = malloc((size_t)R * (size_t)C);
    if (!grid) { printf("ERR\n"); return 0; }

    int sCount = 0, eCount = 0;
    int sr = -1, sc = -1, er = -1, ec = -1;

    // Read R rows. Use a buffer large enough for C plus possible extra chars.
    // We must detect if line length != C.
    // Read char by char until newline or EOF.
    for (int i = 0; i < R; i++) {
        int len = 0;
        int c;
        int overflow = 0;
        // We'll store up to C chars, but count all until newline/EOF.
        while ((c = getchar()) != '\n' && c != EOF) {
            if (len < C) {
                grid[(size_t)i * C + len] = (char)c;
            } else {
                overflow = 1;
            }
            len++;
        }
        if (c == EOF && len == 0 && i < R) {
            // missing row
            printf("ERR\n");
            free(grid);
            return 0;
        }
        if (len != C || overflow) {
            printf("ERR\n");
            free(grid);
            return 0;
        }
        // validate chars
        for (int j = 0; j < C; j++) {
            char g = grid[(size_t)i * C + j];
            if (g == 'S') { sCount++; sr = i; sc = j; }
            else if (g == 'E') { eCount++; er = i; ec = j; }
            else if (g != '.' && g != '#') {
                printf("ERR\n");
                free(grid);
                return 0;
            }
        }
    }
    // ignore anything after R-th row: we simply don't read further.

    if (sCount != 1 || eCount != 1) {
        printf("ERR\n");
        free(grid);
        return 0;
    }

    // BFS
    int *dist = malloc((size_t)R * (size_t)C * sizeof(int));
    if (!dist) { printf("ERR\n"); free(grid); return 0; }
    for (size_t i = 0; i < (size_t)R * (size_t)C; i++) dist[i] = -1;

    int *queue = malloc((size_t)R * (size_t)C * sizeof(int));
    if (!queue) { printf("ERR\n"); free(grid); free(dist); return 0; }

    int qhead = 0, qtail = 0;
    dist[(size_t)sr * C + sc] = 0;
    queue[qtail++] = sr * C + sc;

    int dr[4] = {-1, 1, 0, 0};
    int dc[4] = {0, 0, -1, 1};

    while (qhead < qtail) {
        int cur = queue[qhead++];
        int r = cur / C;
        int c = cur % C;
        if (r == er && c == ec) break;
        for (int d = 0; d < 4; d++) {
            int nr = r + dr[d];
            int nc = c + dc[d];
            if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
            if (grid[(size_t)nr * C + nc] == '#') continue;
            int idx = nr * C + nc;
            if (dist[idx] == -1) {
                dist[idx] = dist[cur] + 1;
                queue[qtail++] = idx;
            }
        }
    }

    int ans = dist[(size_t)er * C + ec];
    printf("%d\n", ans);

    free(queue);
    free(dist);
    free(grid);
    return 0;
}
