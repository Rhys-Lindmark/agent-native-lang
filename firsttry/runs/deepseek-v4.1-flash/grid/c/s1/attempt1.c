#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    int R, C;
    if (scanf("%d %d", &R, &C) != 2) {
        printf("ERR\n");
        return 0;
    }
    // consume rest of first line
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF) {}

    if (R < 1 || C < 1 || R > 300 || C > 300) {
        printf("ERR\n");
        return 0;
    }

    char **grid = malloc(sizeof(char*) * (size_t)R);
    if (!grid) { printf("ERR\n"); return 0; }
    int ok = 1;
    int sCount = 0, eCount = 0;
    int sr = -1, sc = -1, er = -1, ec = -1;

    for (int i = 0; i < R; i++) {
        grid[i] = malloc((size_t)C + 1);
        if (!grid[i]) { ok = 0; }
    }

    for (int i = 0; i < R && ok; i++) {
        int len = 0;
        int c;
        while ((c = getchar()) != '\n' && c != EOF) {
            if (len < C) {
                grid[i][len] = (char)c;
            }
            len++;
        }
        if (len != C) {
            ok = 0;
            break;
        }
        grid[i][C] = '\0';
        for (int j = 0; j < C; j++) {
            char g = grid[i][j];
            if (g != '.' && g != '#' && g != 'S' && g != 'E') {
                ok = 0;
                break;
            }
            if (g == 'S') { sCount++; sr = i; sc = j; }
            if (g == 'E') { eCount++; er = i; ec = j; }
        }
    }

    if (!ok || sCount != 1 || eCount != 1) {
        for (int i = 0; i < R; i++) free(grid[i]);
        free(grid);
        printf("ERR\n");
        return 0;
    }

    // BFS
    int *dist = malloc(sizeof(int) * (size_t)(R * C));
    int *queue = malloc(sizeof(int) * (size_t)(R * C));
    if (!dist || !queue) {
        for (int i = 0; i < R; i++) free(grid[i]);
        free(grid); free(dist); free(queue);
        printf("ERR\n");
        return 0;
    }
    for (int i = 0; i < R * C; i++) dist[i] = -1;

    int head = 0, tail = 0;
    int startIdx = sr * C + sc;
    dist[startIdx] = 0;
    queue[tail++] = startIdx;

    int dr[4] = {-1, 1, 0, 0};
    int dc[4] = {0, 0, -1, 1};

    while (head < tail) {
        int cur = queue[head++];
        int r = cur / C;
        int c = cur % C;
        if (r == er && c == ec) break;
        for (int k = 0; k < 4; k++) {
            int nr = r + dr[k];
            int nc = c + dc[k];
            if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
            if (grid[nr][nc] == '#') continue;
            int nidx = nr * C + nc;
            if (dist[nidx] != -1) continue;
            dist[nidx] = dist[cur] + 1;
            queue[tail++] = nidx;
        }
    }

    int endIdx = er * C + ec;
    printf("%d\n", dist[endIdx]);

    for (int i = 0; i < R; i++) free(grid[i]);
    free(grid); free(dist); free(queue);
    return 0;
}
