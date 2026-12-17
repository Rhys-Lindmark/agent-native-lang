#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>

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
        // Read a line. We need to handle the case where the last line may lack newline.
        // Use fgets to read up to C+1 chars (including possible \n or \r\n).
        // But careful: if the line is exactly C chars and then EOF without newline,
        // fgets will still read it but not include a newline.
        // If there's a \r\n, we need to strip both.
        
        char buf[64]; // Max C is 300, so buffer needs to be at least 302. Let's use larger.
        // Actually, let's dynamically allocate or just use a sufficiently large static buffer.
        // Since C <= 300, a buffer of 512 is safe.
        char line[512];
        if (!fgets(line, sizeof(line), stdin)) {
            err = 1;
            break;
        }
        
        size_t len = strlen(line);
        // Strip trailing \r and \n if present
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            len--;
        }
        
        // Now check length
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
        if (err) break;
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
    for (int i = 0; i < total; i++) dist[i] = -1;
    
    // Queue using array
    int *q_r = malloc(total * sizeof(int));
    int *q_c = malloc(total * sizeof(int));
    if (!q_r || !q_c) {
        printf("ERR\n");
        free(grid); free(dist); free(q_r); free(q_c);
        return 0;
    }
    
    int head = 0, tail = 0;
    q_r[tail] = sr; q_c[tail] = sc; tail++;
    dist[sr * C + sc] = 0;
    
    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};
    
    int found = 0;
    while (head < tail) {
        int cr = q_r[head];
        int cc = q_c[head];
        head++;
        
        if (cr == er && cc == ec) {
            found = 1;
            break;
        }
        
        int cur_dist = dist[cr * C + cc];
        
        for (int d = 0; d < 4; d++) {
            int nr = cr + dr[d];
            int nc = cc + dc[d];
            
            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                int idx = nr * C + nc;
                if (grid[idx] != '#' && dist[idx] == -1) {
                    dist[idx] = cur_dist + 1;
                    q_r[tail] = nr;
                    q_c[tail] = nc;
                    tail++;
                }
            }
        }
    }
    
    if (found) {
        printf("%d\n", dist[er * C + ec]);
    } else {
        printf("-1\n");
    }
    
    free(grid);
    free(dist);
    free(q_r);
    free(q_c);
    
    return 0;
}
