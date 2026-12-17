#include <iostream>
#include <vector>
#include <string>
#include <numeric>

/**
 * This program implements a Disjoint Set Union (DSU) data structure
 * to handle connectivity queries, group sizes, and the total number of groups.
 */

struct DSU {
    std::vector<int> parent;
    std::vector<int> sz;
    int num_groups;

    DSU(int n) {
        parent.resize(n + 1);
        sz.assign(n + 1, 1);
        std::iota(parent.begin(), parent.end(), 0);
        num_groups = n;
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
            if (sz[root_i] < sz[root_j])
                std::swap(root_i, root_j);
            parent[root_j] = root_i;
            sz[root_i] += sz[root_j];
            num_groups--;
        }
    }

    int get_size(int i) {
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

    long long n_in;
    if (!(std::cin >> n_in)) return 0;
    
    // N is up to 200,000, fits in int
    int N = static_cast<int>(n_in);
    DSU dsu(N);

    std::string cmd;
    while (std::cin >> cmd) {
        if (cmd == "U") {
            long long a, b;
            if (!(std::cin >> a >> b)) break;
            if (a < 1 || a > N || b < 1 || b > N) {
                std::cout << "ERR\n";
            } else {
                dsu.unite(static_cast<int>(a), static_cast<int>(b));
            }
        } else if (cmd == "Q") {
            long long a, b;
            if (!(std::cin >> a >> b)) break;
            if (a < 1 || a > N || b < 1 || b > N) {
                std::cout << "ERR\n";
            } else {
                std::cout << (dsu.connected(static_cast<int>(a), static_cast<int>(b)) ? "YES\n" : "NO\n");
            }
        } else if (cmd == "S") {
            long long a;
            if (!(std::cin >> a)) break;
            if (a < 1 || a > N) {
                std::cout << "ERR\n";
            } else {
                std::cout << dsu.get_size(static_cast<int>(a)) << "\n";
            }
        } else if (cmd == "C") {
            std::cout << dsu.num_groups << "\n";
        }
    }

    return 0;
}

