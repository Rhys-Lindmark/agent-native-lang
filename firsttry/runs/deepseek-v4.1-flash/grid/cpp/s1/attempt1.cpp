#include <iostream>
#include <vector>
#include <string>
#include <queue>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int R, C;
    if (!(std::cin >> R >> C)) {
        std::cout << "ERR\n";
        return 0;
    }
    if (R < 1 || R > 300 || C < 1 || C > 300) {
        std::cout << "ERR\n";
        return 0;
    }

    // consume rest of first line
    std::string firstLine;
    std::getline(std::cin, firstLine);

    std::vector<std::string> grid(R);
    bool err = false;
    for (int i = 0; i < R; ++i) {
        std::string line;
        if (!std::getline(std::cin, line)) {
            err = true;
            break;
        }
        if ((int)line.size() != C) {
            err = true;
            break;
        }
        for (char ch : line) {
            if (ch != '.' && ch != '#' && ch != 'S' && ch != 'E') {
                err = true;
                break;
            }
        }
        if (err) break;
        grid[i] = line;
    }

    if (err) {
        std::cout << "ERR\n";
        return 0;
    }

    int sCount = 0, eCount = 0;
    int sr = -1, sc = -1, er = -1, ec = -1;
    for (int r = 0; r < R; ++r) {
        for (int c = 0; c < C; ++c) {
            if (grid[r][c] == 'S') { ++sCount; sr = r; sc = c; }
            else if (grid[r][c] == 'E') { ++eCount; er = r; ec = c; }
        }
    }
    if (sCount != 1 || eCount != 1) {
        std::cout << "ERR\n";
        return 0;
    }

    std::vector<std::vector<int>> dist(R, std::vector<int>(C, -1));
    std::queue<std::pair<int,int>> q;
    dist[sr][sc] = 0;
    q.push({sr, sc});

    const int dr[4] = {-1, 1, 0, 0};
    const int dc[4] = {0, 0, -1, 1};

    while (!q.empty()) {
        auto [r, c] = q.front();
        q.pop();
        for (int k = 0; k < 4; ++k) {
            int nr = r + dr[k], nc = c + dc[k];
            if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
            if (grid[nr][nc] == '#') continue;
            if (dist[nr][nc] != -1) continue;
            dist[nr][nc] = dist[r][c] + 1;
            q.push({nr, nc});
        }
    }

    std::cout << dist[er][ec] << "\n";
    return 0;
}
