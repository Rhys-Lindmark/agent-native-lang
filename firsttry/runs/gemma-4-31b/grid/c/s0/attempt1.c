#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_DIM 300

typedef struct {
    int r, c;
} Point;

int main(void) {
    int R, C;
    if (scanf("%d %d", &R, &C) != 2) {
        return 0; 
    }

    // Basic bounds check based on task description
    if (R < 1 || R > MAX_DIM || C < 1 || C > MAX_DIM) {
        printf("ERR\n");
        return 0;
    }

    char grid[MAX_DIM][MAX_DIM + 1];
    Point start = {-1, -1}, end = {-1, -1};
    int s_count = 0, e_count = 0;

    // Consume newline after R C
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF);

    for (int i = 0; i < R; i++) {
        char line[MAX_DIM * 2 + 10]; // Buffer to detect length errors
        if (fgets(line, sizeof(line), stdin) == NULL) {
            printf("ERR\n");
            return 0;
        }

        // Remove trailing newline if present
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') {
            line[--len] = '\0';
        }

        if (len != (size_t)C) {
            printf("ERR\n");
            return 0;
        }

        for (int j = 0; j < C; j++) {
            char cell = line[j];
            if (cell != '.' && cell != '#' && cell != 'S' && cell != 'E') {
                printf("ERR\n");
                return 0;
            }
            if (cell == 'S') {
                start.r = i;
                start.c = j;
                s_count++;
            } else if (cell == 'E') {
                end.r = i;
                end.c = j;
                e_count++;
            }
            grid[i][j] = cell;
        }
    }

    if (s_count != 1 || e_count != 1) {
        printf("ERR\n");
        return 0;
    }

    // BFS for shortest path
    int dist[MAX_DIM][MAX_DIM];
    memset(dist, -1, sizeof(dist));
    Point queue[MAX_DIM * MAX_DIM];
    int head = 0, tail = 0;

    dist[start.r][start.c] = 0;
    queue[tail++] = start;

    int dr[] = {-1, 1, 0, 0};
    int dc[] = {0, 0, -1, 1};

    while (head < tail) {
        Point curr = queue[head++];
        if (curr.r == end.r && curr.c == end.c) {
            printf("%d\n", dist[curr.r][curr.c]);
            return 0;
        }

        for (int i = 0; i < 4; i++) {
            int nr = curr.r + dr[i];
            int nc = curr.c + dc[i];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (grid[nr][nc] != '#' && dist[nr][nc] == -1) {
                    dist[nr][nc] = dist[curr.r][curr.c] + 1;
                    queue[tail++] = (Point){nr, nc};
                }
            }
        }
    }

    printf("-1\n");
    return 0;
}

