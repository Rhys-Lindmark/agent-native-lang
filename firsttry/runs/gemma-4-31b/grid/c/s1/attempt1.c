#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_DIM 300

typedef struct {
    int r, c;
} Node;

int main(void) {
    int R, C;
    if (scanf("%d %d", &R, &C) != 2) {
        return 0;
    }

    // Basic bounds check for the grid dimensions
    if (R < 1 || R > MAX_DIM || C < 1 || C > MAX_DIM) {
        // The prompt says 1 <= R, C <= 300, but doesn't specify ERR for out-of-bounds.
        // However, we must handle the memory safely.
    }

    char grid[MAX_DIM][MAX_DIM + 1];
    int start_r = -1, start_c = -1;
    int end_r = -1, end_c = -1;
    int s_count = 0, e_count = 0;

    // Consume the newline after R C
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF);

    for (int i = 0; i < R; i++) {
        char line[MAX_DIM * 2 + 2]; // Buffer for reading
        if (fgets(line, sizeof(line), stdin) == NULL) {
            printf("ERR\n");
            return 0;
        }

        // Remove trailing newline/carriage return
        size_t len = strlen(line);
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) {
            line[--len] = '\0';
        }

        if ((int)len != C) {
            printf("ERR\n");
            return 0;
        }

        for (int j = 0; j < C; j++) {
            char cell = line[j];
            if (cell != '.' && cell != '#' && cell != 'S' && cell != 'E') {
                printf("ERR\n");
                return 0;
            }
            grid[i][j] = cell;
            if (cell == 'S') {
                start_r = i; start_c = j;
                s_count++;
            } else if (cell == 'E') {
                end_r = i; end_c = j;
                e_count++;
            }
        }
    }

    if (s_count != 1 || e_count != 1) {
        printf("ERR\n");
        return 0;
    }

    // BFS for shortest path
    int dist[MAX_DIM][MAX_DIM];
    memset(dist, -1, sizeof(dist));
    
    Node queue[MAX_DIM * MAX_DIM];
    int head = 0, tail = 0;

    dist[start_r][start_c] = 0;
    queue[tail++] = (Node){start_r, start_c};

    int dr[] = {-1, 1, 0, 0};
    int dc[] = {0, 0, -1, 1};

    while (head < tail) {
        Node curr = queue[head++];
        
        if (curr.r == end_r && curr.c == end_c) {
            printf("%d\n", dist[curr.r][curr.c]);
            return 0;
        }

        for (int i = 0; i < 4; i++) {
            int nr = curr.r + dr[i];
            int nc = curr.c + dc[i];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (grid[nr][nc] != '#' && dist[nr][nc] == -1) {
                    dist[nr][nc] = dist[curr.r][curr.c] + 1;
                    queue[tail++] = (Node){nr, nc};
                }
            }
        }
    }

    printf("-1\n");
    return 0;
}

