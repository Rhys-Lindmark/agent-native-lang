#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int grid[300][300];
static int dist[300][300];
static int q_r[90000], q_c[90000];

int main(void) {
    int R, C;
    if (scanf("%d %d", &R, &C) != 2) {
        printf("ERR\n");
        return 0;
    }
    if (R < 1 || R > 300 || C < 1 || C > 300) {
        printf("ERR\n");
        return 0;
    }

    char line[4096];
    int sr = -1, sc = -1, er = -1, ec = -1;
    int s_count = 0, e_count = 0;
    int err = 0;

    // Consume the newline after R C
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF);

    for (int i = 0; i < R; i++) {
        if (!fgets(line, sizeof(line), stdin)) {
            err = 1;
            break;
        }
        // Remove trailing newline or carriage return if present
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            len--;
        }
        line[len] = '\0';

        if ((int)len != C) {
            err = 1;
            break;
        }

        for (int j = 0; j < C; j++) {
            char c_val = line[j];
            if (c_val == '.') {
                grid[i][j] = 0;
            } else if (c_val == '#') {
                grid[i][j] = 1;
            } else if (c_val == 'S') {
                grid[i][j] = 0;
                sr = i; sc = j;
                s_count++;
            } else if (c_val == 'E') {
                grid[i][j] = 0;
                er = i; ec = j;
                e_count++;
            } else {
                err = 1;
                break;
            }
        }
        if (err) break;
    }

    if (err || s_count != 1 || e_count != 1) {
        printf("ERR\n");
        return 0;
    }

    // BFS
    for (int i = 0; i < R; i++)
        for (int j = 0; j < C; j++)
            dist[i][j] = -1;

    int head = 0, tail = 0;
    q_r[tail] = sr; q_c[tail] = sc; tail++;
    dist[sr][sc] = 0;

    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};

    while (head < tail) {
        int r = q_r[head];
        int c = q_c[head];
        head++;

        if (r == er && c == ec) {
            printf("%d\n", dist[r][c]);
            return 0;
        }

        for (int d = 0; d < 4; d++) {
            int nr = r + dr[d];
            int nc = c + dc[d];
            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (grid[nr][nc] == 0 && dist[nr][nc] == -1) {
                    dist[nr][nc] = dist[r][c] + 1;
                    q_r[tail] = nr;
                    q_c[tail] = nc;
                    tail++;
                }
            }
        }
    }

    printf("-1\n");
    return 0;
}
