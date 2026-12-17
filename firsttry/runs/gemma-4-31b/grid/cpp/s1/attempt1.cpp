#include <iostream>
#include <vector>
#include <string>
#include <queue>

using namespace std;

/**
 * The problem asks for the shortest path in a grid maze from 'S' to 'E'.
 * Constraints: R, C <= 300.
 * Error conditions: 
 * 1. Row count < R.
 * 2. Any row length != C.
 * 3. Any character not in {'.', '#', 'S', 'E'}.
 * 4. Not exactly one 'S' and exactly one 'E'.
 */

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int R, C;
    if (!(cin >> R >> C)) return 0;

    vector<string> grid(R);
    int s_count = 0, e_count = 0;
    int start_r = -1, start_c = -1;
    int end_r = -1, end_c = -1;

    string line;
    getline(cin, line); // Consume the rest of the first line

    for (int i = 0; i < R; ++i) {
        if (!getline(cin, line)) {
            cout << "ERR" << endl;
            return 0;
        }
        if (line.length() != (size_t)C) {
            cout << "ERR" << endl;
            return 0;
        }
        for (int j = 0; j < C; ++j) {
            char c = line[j];
            if (c == 'S') {
                s_count++;
                start_r = i;
                start_c = j;
            } else if (c == 'E') {
                e_count++;
                end_r = i;
                end_c = j;
            } else if (c != '.' && c != '#') {
                cout << "ERR" << endl;
                return 0;
            }
        }
        grid[i] = line;
    }

    if (s_count != 1 || e_count != 1) {
        cout << "ERR" << endl;
        return 0;
    }

    // BFS for shortest path
    vector<vector<int>> dist(R, vector<int>(C, -1));
    queue<pair<int, int>> q;

    dist[start_r][start_c] = 0;
    q.push({start_r, start_c});

    int dr[] = {-1, 1, 0, 0};
    int dc[] = {0, 0, -1, 1};

    while (!q.empty()) {
        pair<int, int> curr = q.front();
        q.pop();

        int r = curr.first;
        int c = curr.second;

        if (r == end_r && c == end_c) {
            cout << dist[r][c] << endl;
            return 0;
        }

        for (int i = 0; i < 4; ++i) {
            int nr = r + dr[i];
            int nc = c + dc[i];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (grid[nr][nc] != '#' && dist[nr][nc] == -1) {
                    dist[nr][nc] = dist[r][c] + 1;
                    q.push({nr, nc});
                }
            }
        }
    }

    cout << -1 << endl;
    return 0;
}

