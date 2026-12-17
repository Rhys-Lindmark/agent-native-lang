#include <iostream>
#include <vector>
#include <string>
#include <queue>
#include <algorithm>

int main() {
    int R, C;
    if (!(std::cin >> R >> C)) {
        std::cout << "ERR" << std::endl;
        return 0;
    }

    // Consume the newline after R and C
    std::cin.ignore();

    std::vector<std::string> grid(R);
    int start_r = -1, start_c = -1;
    int end_r = -1, end_c = -1;
    int num_starts = 0, num_ends = 0;
    bool error = false;

    for (int i = 0; i < R; ++i) {
        if (!std::getline(std::cin, grid[i])) {
            // Row missing
            error = true;
            break;
        }
        if ((int)grid[i].size() != C) {
            error = true;
            break;
        }
        for (int j = 0; j < C; ++j) {
            char ch = grid[i][j];
            if (ch == 'S') {
                num_starts++;
                start_r = i;
                start_c = j;
            } else if (ch == 'E') {
                num_ends++;
                end_r = i;
                end_c = j;
            } else if (ch != '.' && ch != '#') {
                error = true;
                break;
            }
        }
        if (error) break;
    }

    if (error || num_starts != 1 || num_ends != 1) {
        std::cout << "ERR" << std::endl;
        return 0;
    }

    // BFS to find shortest path
    std::vector<std::vector<int>> dist(R, std::vector<int>(C, -1));
    std::queue<std::pair<int, int>> q;

    dist[start_r][start_c] = 0;
    q.push({start_r, start_c});

    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};

    while (!q.empty()) {
        auto [r, c] = q.front();
        q.pop();

        if (r == end_r && c == end_c) {
            break;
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

    std::cout << dist[end_r][end_c] << std::endl;

    return 0;
}
