#include <iostream>
#include <vector>
#include <string>
#include <sstream>
#include <cstdint>

class UnionFind {
public:
    std::vector<int64_t> parent;
    std::vector<int64_t> size;
    int64_t groups;

    UnionFind(int n) : parent(n + 1), size(n + 1, 1), groups(n) {
        for (int i = 1; i <= n; ++i) {
            parent[i] = i;
        }
    }

    int find(int x) {
        if (parent[x] != x) {
            parent[x] = find(parent[x]);
        }
        return parent[x];
    }

    void unite(int a, int b) {
        int rootA = find(a);
        int rootB = find(b);
        if (rootA == rootB) return;
        
        // Union by size
        if (size[rootA] < size[rootB]) {
            std::swap(rootA, rootB);
        }
        parent[rootB] = rootA;
        size[rootA] += size[rootB];
        --groups;
    }

    bool connected(int a, int b) {
        return find(a) == find(b);
    }

    int group_size(int a) {
        return size[find(a)];
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int N;
    if (!(std::cin >> N)) {
        return 0;
    }

    UnionFind uf(N);

    std::string line;
    // Read the rest of the first line after N to handle any trailing whitespace/newline properly
    std::getline(std::cin, line); 

    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::istringstream iss(line);
        std::string cmd;
        if (!(iss >> cmd)) continue;

        if (cmd == "U") {
            int64_t a, b;
            if (!(iss >> a >> b)) {
                std::cout << "ERR\n";
                continue;
            }
            if (a < 1 || a > N || b < 1 || b > N) {
                std::cout << "ERR\n";
                continue;
            }
            uf.unite(static_cast<int>(a), static_cast<int>(b));
        } else if (cmd == "Q") {
            int64_t a, b;
            if (!(iss >> a >> b)) {
                std::cout << "ERR\n";
                continue;
            }
            if (a < 1 || a > N || b < 1 || b > N) {
                std::cout << "ERR\n";
                continue;
            }
            if (uf.connected(static_cast<int>(a), static_cast<int>(b))) {
                std::cout << "YES\n";
            } else {
                std::cout << "NO\n";
            }
        } else if (cmd == "S") {
            int64_t a;
            if (!(iss >> a)) {
                std::cout << "ERR\n";
                continue;
            }
            if (a < 1 || a > N) {
                std::cout << "ERR\n";
                continue;
            }
            std::cout << uf.group_size(static_cast<int>(a)) << "\n";
        } else if (cmd == "C") {
            std::cout << uf.groups << "\n";
        } else {
            // Unknown command? The problem doesn't specify, but we just ignore or print ERR.
            // Given the strict input format description, this shouldn't happen.
            // But to be safe, if there's extra tokens it might be an error.
            // Let's check if there are more tokens for C which should have none.
            std::string dummy;
            if (iss >> dummy) {
                 std::cout << "ERR\n";
            }
        }
    }

    return 0;
}
