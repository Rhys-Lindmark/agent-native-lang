#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <limits.h>

#define MAX_SIZE 300

typedef struct {
    int row, col;
} Point;

typedef struct {
    Point points[MAX_SIZE * MAX_SIZE];
    int front, rear, size;
} Queue;

void init_queue(Queue *q) {
    q->front = 0;
    q->rear = -1;
    q->size = 0;
}

bool is_empty(Queue *q) {
    return q->size == 0;
}

void enqueue(Queue *q, Point p) {
    q->rear = (q->rear + 1) % (MAX_SIZE * MAX_SIZE);
    q->points[q->rear] = p;
    q->size++;
}

Point dequeue(Queue *q) {
    Point p = q->points[q->front];
    q->front = (q->front + 1) % (MAX_SIZE * MAX_SIZE);
    q->size--;
    return p;
}

int bfs(char grid[MAX_SIZE][MAX_SIZE], int R, int C, Point start, Point end) {
    int dist[MAX_SIZE][MAX_SIZE];
    for (int i = 0; i < R; i++) {
        for (int j = 0; j < C; j++) {
            dist[i][j] = INT_MAX;
        }
    }

    Queue q;
    init_queue(&q);
    enqueue(&q, start);
    dist[start.row][start.col] = 0;

    int dr[] = {-1, 1, 0, 0};
    int dc[] = {0, 0, -1, 1};

    while (!is_empty(&q)) {
        Point current = dequeue(&q);
        if (current.row == end.row && current.col == end.col) {
            return dist[current.row][current.col];
        }

        for (int i = 0; i < 4; i++) {
            int nr = current.row + dr[i];
            int nc = current.col + dc[i];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C &&
                grid[nr][nc] != '#' && dist[nr][nc] == INT_MAX) {
                dist[nr][nc] = dist[current.row][current.col] + 1;
                Point next = {nr, nc};
                enqueue(&q, next);
            }
        }
    }

    return -1;
}

int main() {
    int R, C;
    if (scanf("%d %d", &R, &C) != 2) {
        printf("ERR\n");
        return 0;
    }

    if (R < 1 || R > MAX_SIZE || C < 1 || C > MAX_SIZE) {
        printf("ERR\n");
        return 0;
    }

    char grid[MAX_SIZE][MAX_SIZE + 1]; // +1 for null terminator
    Point start = {-1, -1}, end = {-1, -1};
    int found_start = 0, found_end = 0;

    for (int i = 0; i < R; i++) {
        if (scanf("%s", grid[i]) != 1) {
            // Missing row
            printf("ERR\n");
            return 0;
        }

        if (strlen(grid[i]) != (size_t)C) {
            // Incorrect length
            printf("ERR\n");
            return 0;
        }

        for (int j = 0; j < C; j++) {
            switch (grid[i][j]) {
                case 'S':
                    if (found_start) {
                        printf("ERR\n");
                        return 0;
                    }
                    start.row = i;
                    start.col = j;
                    found_start = 1;
                    break;
                case 'E':
                    if (found_end) {
                        printf("ERR\n");
                        return 0;
                    }
                    end.row = i;
                    end.col = j;
                    found_end = 1;
                    break;
                case '.':
                case '#':
                    break;
                default:
                    printf("ERR\n");
                    return 0;
            }
        }
    }

    if (!found_start || !found_end) {
        printf("ERR\n");
        return 0;
    }

    int result = bfs(grid, R, C, start, end);
    printf("%d\n", result);

    return 0;
}
