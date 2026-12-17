#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <limits.h>

#define MAX_DIM 300

typedef struct {
    int r, c;
} Pos;

typedef struct {
    Pos pos;
    int dist;
} QueueItem;

static char grid[MAX_DIM][MAX_DIM + 1];
static bool visited[MAX_DIM][MAX_DIM];

static int dirs[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

int main(void) {
    int R, C;
    if (scanf("%d %d", &R, &C) != 2) {
        printf("ERR\n");
        return 0;
    }
    if (R < 1 || R > MAX_DIM || C < 1 || C > MAX_DIM) {
        printf("ERR\n");
        return 0;
    }

    int start_r = -1, start_c = -1;
    int end_r = -1, end_c = -1;
    int count_S = 0, count_E = 0;

    for (int i = 0; i < R; i++) {
        if (scanf("%300s", grid[i]) != 1) {
            printf("ERR\n");
            return 0;
        }
        size_t len = strlen(grid[i]);
        if (len != (size_t)C) {
            printf("ERR\n");
            return 0;
        }
        for (size_t j = 0; j < len; j++) {
            char c = grid[i][j];
            if (c != '.' && c != '#' && c != 'S' && c != 'E') {
                printf("ERR\n");
                return 0;
            }
            if (c == 'S') {
                start_r = i;
                start_c = (int)j;
                count_S++;
            } else if (c == 'E') {
                end_r = i;
                end_c = (int)j;
                count_E++;
            }
        }
    }

    if (count_S != 1 || count_E != 1) {
        printf("ERR\n");
        return 0;
    }

    memset(visited, 0, sizeof(visited));

    Pos start = {start_r, start_c};
    Pos end = {end_r, end_c};

    QueueItem queue[2 * MAX_DIM * MAX_DIM];
    int front = 0, rear = 0;
    queue[rear++] = (QueueItem){start, 0};
    visited[start.r][start.c] = true;

    int result = -1;

    while (front < rear) {
        QueueItem current = queue[front++];

        if (current.pos.r == end.r && current.pos.c == end.c) {
            result = current.dist;
            break;
        }

        for (int i = 0; i < 4; i++) {
            int nr = current.pos.r + dirs[i][0];
            int nc = current.pos.c + dirs[i][1];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (!visited[nr][nc] && grid[nr][nc] != '#') {
                    visited[nr][nc] = true;
                    queue[rear++] = (QueueItem){{nr, nc}, current.dist + 1};
                }
            }
        }
    }

    printf("%d\n", result);
    return 0;
}
