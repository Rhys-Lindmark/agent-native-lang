#include <iostream>
#include <vector>
#include <string>
#include <queue>
#include <utility>

int main() {
    int R, C;
    if (!(std::cin >> R >> C)) {
        std::cout << "ERR\n";
        return 0;
    }
    
    if (R < 1 || R > 300 || C < 1 || C > 300) {
        std::cout << "ERR\n";
        return 0;
    }
    
    // Skip the newline after R and C
    std::cin.ignore();
    
    std::vector<std::string> grid(R);
    int start_r = -1, start_c = -1;
    int end_r = -1, end_c = -1;
    int s_count = 0, e_count = 0;
    
    bool error = false;
    
    for (int i = 0; i < R; ++i) {
        if (!std::getline(std::cin, grid[i])) {
            error = true;
            break;
        }
        
        // Check length
        if ((int)grid[i].size() != C) {
            error = true;
            break;
        }
        
        for (int j = 0; j < C; ++j) {
            char ch = grid[i][j];
            if (ch == 'S') {
                s_count++;
                start_r = i;
                start_c = j;
            } else if (ch == 'E') {
                e_count++;
                end_r = i;
                end_c = j;
            } else if (ch != '.' && ch != '#') {
                error = true;
                break;
            }
        }
        if (error) break;
    }
    
    if (error || s_count != 1 || e_count != 1) {
        std::cout << "ERR\n";
        return 0;
    }
    
    // BFS
    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};
    
    std::vector<std::vector<int>> dist(R, std::vector<int>(C, -1));
    std::queue<std::pair<int,int>> q;
    
    dist[start_r][start_c] = 0;
    q.push({start_r, start_c});
    
    while (!q.empty()) {
        auto [r, c] = q.front();
        q.pop();
        
        if (r == end_r && c == end_c) {
            std::cout << dist[r][c] << "\n";
            return 0;
        }
        
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d];
            int nc = c + dc[d];
            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (dist[nr][nc] == -1 && grid[nr][nc] != '#') {
                    dist[nr][nc] = dist[r][c] + 1;
                    q.push({nr, nc});
                }
            }
        }
    }
    
    std::cout << "-1\n";
    return 0;
}
