#include <iostream>
#include <vector>
#include <string>
#include <sstream>

/**
 * Disjoint Set Union (DSU) implementation.
 * Uses path compression and union by size to ensure near-constant time complexity.
 */
struct DSU {
    std::vector<int> parent;
    std::vector<int> sz;
    int num_groups;

    DSU(int n) {
        parent.resize(n + 1);
        sz.assign(n + 1, 1);
        num_groups = n;
        for (int i = 1; i <= n; ++i) {
            parent[i] = i;
        }
    }

    int find(int i) {
        if (parent[i] == i)
            return i;
        return parent[i] = find(parent[i]);
    }

    void unite(int i, int j) {
        int root_i = find(i);
        int root_j = find(j);
        if (root_i != root_j) {
            if (sz[root_i] < sz[root_j]) {
                std::swap(root_i, root_j);
            }
            parent[root_j] = root_i;
            sz[root_i] += sz[root_j];
            num_groups--;
        }
    }

    int size(int i) {
        return sz[find(i)];
    }

    bool connected(int i, int j) {
        return find(i) == find(j);
    }
};

int main() {
    // Optimize I/O performance
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    long long N_long;
    if (!(std::cin >> N_long)) return 0;
    
    // N is guaranteed to be 1 <= N <= 200,000
    int N = static_cast<int>(N_long);
    DSU dsu(N);

    std::string line;
    // Consume the newline after N
    std::getline(std::cin, line);

    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        
        std::stringstream ss(line);
        char cmd;
        if (!(ss >> cmd)) continue;

        if (cmd == 'U') {
            long long a, b;
            if (ss >> a >> b) {
                if (a >= 1 && a <= N && b >= 1 && b <= N) {
                    dsu.unite(static_cast<int>(a), static_cast<int>(b));
                } else {
                    std::cout << "ERR\n";
                }
            } else {
                std::cout << "ERR\n";
            }
        } else if (cmd == 'Q') {
            long long a, b;
            if (ss >> a >> b) {
                if (a >= 1 && a <= N && b >= 1 && b <= N) {
                    std::cout << (dsu.connected(static_cast<int>(a), static_cast<int>(b)) ? "YES\n" : "NO\n");
                } else {
                    std::cout << "ERR\n";
                }
            } else {
                std::cout << "ERR\n";
            }
        } else if (cmd == 'S') {
            long long a;
            if (ss >> a) {
                if (a >= 1 && a <= N) {
                    std::cout << dsu.size(static_cast<int>(a)) << "\n";
                } else {
                    std::cout << "ERR\n";
                }
            } else {
                std::cout << "ERR\n";
            }
        } else if (cmd == 'C') {
            std::cout << dsu.num_groups << "\n";
        } else {
            // Undefined command, though not specified in task, we handle it gracefully
            continue;
        }
    }

    return 0;
}
