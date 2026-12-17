#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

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

    char *grid = malloc((size_t)R * (size_t)C);
    if (!grid) {
        printf("ERR\n");
        return 0;
    }

    int sr = -1, sc = -1, er = -1, ec = -1;
    int s_count = 0, e_count = 0;
    int err = 0;

    for (int r = 0; r < R && !err; r++) {
        // We need to read exactly one line. 
        // The problem states rows are exactly C characters from .#SE.
        // Last line may lack newline.
        
        // Use a buffer large enough for max C + newlines
        char line[512];
        if (!fgets(line, sizeof(line), stdin)) {
            err = 1;
            break;
        }
        
        size_t len = strlen(line);
        
        // Strip trailing \r and \n
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            len--;
        }
        
        // Check length
        if ((int)len != C) {
            err = 1;
            break;
        }
        
        for (int c = 0; c < C; c++) {
            char ch = line[c];
            if (ch != '.' && ch != '#' && ch != 'S' && ch != 'E') {
                err = 1;
                break;
            }
            grid[r * C + c] = ch;
            if (ch == 'S') {
                sr = r; sc = c; s_count++;
            } else if (ch == 'E') {
                er = r; ec = c; e_count++;
            }
        }
    }
    
    if (err || s_count != 1 || e_count != 1) {
        printf("ERR\n");
        free(grid);
        return 0;
    }

    // BFS
    int total = R * C;
    int *dist = malloc(total * sizeof(int));
    if (!dist) {
        printf("ERR\n");
        free(grid);
        return 0;
    }
    memset(dist, -1, total * sizeof(int));
    
    // Queue using array of indices or pairs. Using flat index is simpler.
    int *queue = malloc(total * sizeof(int));
    if (!queue) {
        printf("ERR\n");
        free(grid); free(dist);
        return 0;
    }
    
    int head = 0, tail = 0;
    queue[tail++] = sr * C + sc;
    dist[sr * C + sc] = 0;
    
    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};
    
    int found_dist = -1;
    while (head < tail) {
        int idx = queue[head++];
        int cr = idx / C;
        int cc = idx % C;
        
        if (cr == er && cc == ec) {
            found_dist = dist[idx];
            break;
        }
        
        int cur_dist = dist[idx];
        
        for (int d = 0; d < 4; d++) {
            int nr = cr + dr[d];
            int nc = cc + dc[d];
            
            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                int nidx = nr * C + nc;
                if (grid[nidx] != '#' && dist[nidx] == -1) {
                    dist[nidx] = cur_dist + 1;
                    queue[tail++] = nidx;
                }
            }
        }
    }
    
    if (found_dist != -1) {
        printf("%d\n", found_dist);
    } else {
        printf("-1\n");
    }
    
    free(grid);
    free(dist);
    free(queue);
    
    return 0;
}
