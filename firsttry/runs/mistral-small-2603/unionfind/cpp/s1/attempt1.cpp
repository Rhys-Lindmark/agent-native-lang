#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>

struct DSU {
    std::vector<int> parent;
    std::vector<int> size;

    DSU(int n) : parent(n + 1), size(n + 1, 1) {
        for (int i = 1; i <= n; ++i) parent[i] = i;
    }

    int find(int x) {
        while (x != parent[x]) {
            parent[x] = parent[parent[x]]; // Path compression
            x = parent[x];
        }
        return x;
    }

    bool unite(int x, int y) {
        x = find(x);
        y = find(y);
        if (x == y) return false;
        if (size[x] < size[y]) std::swap(x, y);
        parent[y] = x;
        size[x] += size[y];
        return true;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int N;
    if (!(std::cin >> N)) return 0;
    DSU dsu(N);

    std::string op;
    int a, b;
    while (std::cin >> op) {
        if (op == "U") {
            std::cin >> a >> b;
            if (a < 1 || a > N || b < 1 || b > N) {
                std::cout << "ERR\n";
                continue;
            }
            dsu.unite(a, b);
        } else if (op == "Q") {
            std::cin >> a >> b;
            if (a < 1 || a > N || b < 1 || b > N) {
                std::cout << "ERR\n";
                continue;
            }
            std::cout << (dsu.find(a) == dsu.find(b) ? "YES\n" : "NO\n");
        } else if (op == "S") {
            std::cin >> a;
            if (a < 1 || a > N) {
                std::cout << "ERR\n";
                continue;
            }
            std::cout << dsu.size[dsu.find(a)] << '\n';
        } else if (op == "C") {
            int groups = 0;
            for (int i = 1; i <= N; ++i) {
                if (dsu.parent[i] == i) ++groups;
            }
            std::cout << groups << '\n';
        }
    }

    return 0;
}
