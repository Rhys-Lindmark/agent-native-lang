#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int R, C;
    if (!(cin >> R >> C)) {
        cout << "ERR\n";
        return 0;
    }

    vector<string> grid(R);
    for (int i = 0; i < R; ++i) {
        if (!(cin >> grid[i])) {
            cout << "ERR\n";
            return 0;
        }
        if ((int)grid[i].size() != C) {
            cout << "ERR\n";
            return 0;
        }
        for (char c : grid[i]) {
            if (c != '.' && c != '#' && c != 'S' && c != 'E') {
                cout << "ERR\n";
                return 0;
            }
        }
    }

    int start_i = -1, start_j = -1, end_i = -1, end_j = -1;
    int countS = 0, countE = 0;
    for (int i = 0; i < R; ++i) {
        for (int j = 0; j < C; ++j) {
            if (grid[i][j] == 'S') {
                start_i = i; start_j = j;
                countS++;
            } else if (grid[i][j] == 'E') {
                end_i = i; end_j = j;
                countE++;
            }
        }
    }

    if (countS != 1 || countE != 1) {
        cout << "ERR\n";
        return 0;
    }

    vector<vector<int>> dist(R, vector<int>(C, -1));
    queue<pair<int, int>> q;
    dist[start_i][start_j] = 0;
    q.emplace(start_i, start_j);

    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};

    while (!q.empty()) {
        auto [r, c] = q.front();
        q.pop();
        if (r == end_i && c == end_j) break;
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d];
            int nc = c + dc[d];
            if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
            if (grid[nr][nc] == '#' || dist[nr][nc] != -1) continue;
            dist[nr][nc] = dist[r][c] + 1;
            q.emplace(nr, nc);
        }
    }

    cout << dist[end_i][end_j] << '\n';
    return 0;
}
