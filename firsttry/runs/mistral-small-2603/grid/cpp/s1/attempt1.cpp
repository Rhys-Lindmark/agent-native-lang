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
    }

    int sr = -1, sc = -1, er = -1, ec = -1;
    for (int r = 0; r < R; ++r) {
        for (int c = 0; c < C; ++c) {
            char ch = grid[r][c];
            if (ch == 'S') {
                if (sr != -1) { cout << "ERR\n"; return 0; }
                sr = r; sc = c;
            } else if (ch == 'E') {
                if (er != -1) { cout << "ERR\n"; return 0; }
                er = r; ec = c;
            } else if (ch != '.' && ch != '#') {
                cout << "ERR\n";
                return 0;
            }
        }
    }

    if (sr == -1 || er == -1) {
        cout << "ERR\n";
        return 0;
    }

    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};

    vector<vector<int>> dist(R, vector<int>(C, -1));
    queue<pair<int, int>> q;
    dist[sr][sc] = 0;
    q.emplace(sr, sc);

    while (!q.empty()) {
        auto [r, c] = q.front();
        q.pop();
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d];
            int nc = c + dc[d];
            if (nr >= 0 && nr < R && nc >= 0 && nc < C && grid[nr][nc] != '#' && dist[nr][nc] == -1) {
                dist[nr][nc] = dist[r][c] + 1;
                q.emplace(nr, nc);
            }
        }
    }

    cout << dist[er][ec] << '\n';
    return 0;
}
