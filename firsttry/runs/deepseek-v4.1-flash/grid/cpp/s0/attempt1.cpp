#include <iostream>
#include <vector>
#include <string>
#include <queue>
#include <utility>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string firstLine;
    if (!std::getline(std::cin, firstLine)) {
        std::cout << "ERR\n";
        return 0;
    }
    // Parse R C
    long long R = -1, C = -1;
    {
        // find first space
        size_t sp = firstLine.find(' ');
        if (sp == std::string::npos) {
            std::cout << "ERR\n";
            return 0;
        }
        std::string a = firstLine.substr(0, sp);
        std::string b = firstLine.substr(sp + 1);
        // trim? The line is always well-formed per statement.
        // Parse as decimal integers manually
        auto parse = [](const std::string& s, long long& out) -> bool {
            if (s.empty()) return false;
            size_t i = 0;
            bool neg = false;
            if (s[0] == '-') { neg = true; i = 1; if (s.size() == 1) return false; }
            long long val = 0;
            for (; i < s.size(); ++i) {
                char c = s[i];
                if (c < '0' || c > '9') return false;
                val = val * 10 + (c - '0');
                if (val > 1000000000000LL) return false;
            }
            out = neg ? -val : val;
            return true;
        };
        if (!parse(a, R) || !parse(b, C)) {
            std::cout << "ERR\n";
            return 0;
        }
    }

    if (R < 1 || R > 300 || C < 1 || C > 300) {
        std::cout << "ERR\n";
        return 0;
    }

    std::vector<std::string> grid;
    grid.reserve((size_t)R);
    bool bad = false;
    for (long long i = 0; i < R; ++i) {
        std::string line;
        if (!std::getline(std::cin, line)) {
            bad = true;
            break;
        }
        if ((long long)line.size() != C) {
            bad = true;
            // still need to consume? We can break; extra input ignored.
            break;
        }
        for (char ch : line) {
            if (ch != '.' && ch != '#' && ch != 'S' && ch != 'E') {
                bad = true;
                break;
            }
        }
        if (bad) break;
        grid.push_back(line);
    }

    if (bad) {
        std::cout << "ERR\n";
        return 0;
    }

    // Count S and E
    long long sCount = 0, eCount = 0;
    long long sr = -1, sc = -1, er = -1, ec = -1;
    for (long long r = 0; r < R; ++r) {
        for (long long c = 0; c < C; ++c) {
            char ch = grid[r][c];
            if (ch == 'S') { ++sCount; sr = r; sc = c; }
            else if (ch == 'E') { ++eCount; er = r; ec = c; }
        }
    }
    if (sCount != 1 || eCount != 1) {
        std::cout << "ERR\n";
        return 0;
    }

    // BFS
    std::vector<std::vector<int>> dist((size_t)R, std::vector<int>((size_t)C, -1));
    std::queue<std::pair<long long,long long>> q;
    dist[(size_t)sr][(size_t)sc] = 0;
    q.push({sr, sc});
    long long dr[4] = {-1, 1, 0, 0};
    long long dc[4] = {0, 0, -1, 1};
    while (!q.empty()) {
        auto [r, c] = q.front(); q.pop();
        if (r == er && c == ec) break;
        for (int k = 0; k < 4; ++k) {
            long long nr = r + dr[k], nc = c + dc[k];
            if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
            if (grid[(size_t)nr][(size_t)nc] == '#') continue;
            if (dist[(size_t)nr][(size_t)nc] != -1) continue;
            dist[(size_t)nr][(size_t)nc] = dist[(size_t)r][(size_t)c] + 1;
            q.push({nr, nc});
        }
    }

    std::cout << dist[(size_t)er][(size_t)ec] << "\n";
    return 0;
}
