#include <cstdio>
#include <cstdint>
#include <vector>
#include <string>
#include <iostream>
#include <cstring>

using namespace std;

struct DSU {
    vector<int> parent;
    vector<int> sz;
    int groups;
    DSU(int n) : parent(n+1), sz(n+1, 1), groups(n) {
        for (int i = 1; i <= n; ++i) parent[i] = i;
    }
    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }
    void unite(int a, int b) {
        int ra = find(a), rb = find(b);
        if (ra == rb) return;
        if (sz[ra] < sz[rb]) swap(ra, rb);
        parent[rb] = ra;
        sz[ra] += sz[rb];
        --groups;
    }
    bool same(int a, int b) {
        return find(a) == find(b);
    }
    int sizeOf(int a) {
        return sz[find(a)];
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    int N;
    if (!(cin >> N)) return 0;
    
    DSU dsu(N);
    string line;
    // consume rest of first line
    getline(cin, line);
    
    while (getline(cin, line)) {
        if (line.empty()) continue;
        // parse command
        size_t pos = 0;
        // skip leading spaces? spec says single spaces; but be tolerant
        while (pos < line.size() && line[pos] == ' ') ++pos;
        if (pos >= line.size()) continue;
        char cmd = line[pos];
        ++pos;
        
        if (cmd == 'C') {
            // no operands
            cout << dsu.groups << '\n';
        } else if (cmd == 'U' || cmd == 'Q') {
            // parse a and b
            while (pos < line.size() && line[pos] == ' ') ++pos;
            if (pos >= line.size()) { cout << "ERR\n"; continue; }
            // parse 64-bit signed integer
            bool negA = false;
            if (line[pos] == '-') { negA = true; ++pos; }
            long long a = 0;
            bool validA = true;
            if (pos >= line.size() || line[pos] < '0' || line[pos] > '9') validA = false;
            while (pos < line.size() && line[pos] >= '0' && line[pos] <= '9') {
                a = a * 10 + (line[pos] - '0');
                if (a > 3000000000000000000LL) { validA = false; while (pos < line.size() && line[pos] >= '0' && line[pos] <= '9') ++pos; break; }
                ++pos;
            }
            if (negA) a = -a;
            
            while (pos < line.size() && line[pos] == ' ') ++pos;
            if (pos >= line.size()) { cout << "ERR\n"; continue; }
            bool negB = false;
            if (line[pos] == '-') { negB = true; ++pos; }
            long long b = 0;
            bool validB = true;
            if (pos >= line.size() || line[pos] < '0' || line[pos] > '9') validB = false;
            while (pos < line.size() && line[pos] >= '0' && line[pos] <= '9') {
                b = b * 10 + (line[pos] - '0');
                if (b > 3000000000000000000LL) { validB = false; while (pos < line.size() && line[pos] >= '0' && line[pos] <= '9') ++pos; break; }
                ++pos;
            }
            if (negB) b = -b;
            
            if (!validA || !validB || a < 1 || a > N || b < 1 || b > N) {
                cout << "ERR\n";
                continue;
            }
            
            if (cmd == 'U') {
                dsu.unite((int)a, (int)b);
            } else {
                cout << (dsu.same((int)a, (int)b) ? "YES\n" : "NO\n");
            }
        } else if (cmd == 'S') {
            while (pos < line.size() && line[pos] == ' ') ++pos;
            if (pos >= line.size()) { cout << "ERR\n"; continue; }
            bool negA = false;
            if (line[pos] == '-') { negA = true; ++pos; }
            long long a = 0;
            bool validA = true;
            if (pos >= line.size() || line[pos] < '0' || line[pos] > '9') validA = false;
            while (pos < line.size() && line[pos] >= '0' && line[pos] <= '9') {
                a = a * 10 + (line[pos] - '0');
                if (a > 3000000000000000000LL) { validA = false; while (pos < line.size() && line[pos] >= '0' && line[pos] <= '9') ++pos; break; }
                ++pos;
            }
            if (negA) a = -a;
            if (!validA || a < 1 || a > N) {
                cout << "ERR\n";
                continue;
            }
            cout << dsu.sizeOf((int)a) << '\n';
        } else {
            cout << "ERR\n";
        }
    }
    return 0;
}
