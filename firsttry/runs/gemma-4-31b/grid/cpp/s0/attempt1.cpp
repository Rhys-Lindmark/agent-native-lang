#include <iostream>
#include <vector>
#include <string>
#include <queue>

using namespace std;

/**
 * Problem: Shortest path in a grid maze.
 * Constraints: R, C <= 300.
 * Rules: 
 * - Validate input dimensions and characters.
 * - Exactly one 'S' and one 'E'.
 * - BFS for shortest path.
 * - Error handling prints "ERR".
 */

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int R, C;
    if (!(cin >> R >> C)) {
        // This case is generally not expected based on problem description
        return 0;
    }

    vector<string> grid(R);
    int startX = -1, startY = -1;
    int endX = -1, endY = -1;
    int sCount = 0, eCount = 0;

    string line;
    getline(cin, line); // Consume the rest of the first line

    for (int i = 0; i < R; ++i) {
        if (!getline(cin, line)) {
            cout << "ERR" << endl;
            return 0;
        }
        
        // The problem states rows are meant to be exactly C characters.
        // We must check if the length is exactly C.
        if (line.length() != (size_t)C) {
            cout << "ERR" << endl;
            return 0;
        }

        for (int j = 0; j < C; ++j) {
            char c = line[j];
            if (c != '.' && c != '#' && c != 'S' && c != 'E') {
                cout << "ERR" << endl;
                return 0;
            }
            if (c == 'S') {
                startX = i;
                startY = j;
                sCount++;
            } else if (c == 'E') {
                endX = i;
                endY = j;
                eCount++;
            }
        }
        grid[i] = line;
    }

    if (sCount != 1 || eCount != 1) {
        cout << "ERR" << endl;
        return 0;
    }

    // BFS for shortest path
    vector<vector<int>> dist(R, vector<int>(C, -1));
    queue<pair<int, int>> q;

    dist[startX][startY] = 0;
    q.push({startX, startY});

    int dx[] = {0, 0, 1, -1};
    int dy[] = {1, -1, 0, 0};

    while (!q.empty()) {
        pair<int, int> curr = q.front();
        q.pop();

        int x = curr.first;
        int y = curr.second;

        if (x == endX && y == endY) {
            cout << dist[x][y] << endl;
            return 0;
        }

        for (int i = 0; i < 4; ++i) {
            int nx = x + dx[i];
            int ny = y + dy[i];

            if (nx >= 0 && nx < R && ny >= 0 && ny < C) {
                if (grid[nx][ny] != '#' && dist[nx][ny] == -1) {
                    dist[nx][ny] = dist[x][y] + 1;
                    q.push({nx, ny});
                }
            }
        }
    }

    cout << -1 << endl;
    return 0;
}

