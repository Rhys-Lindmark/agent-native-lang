#include <iostream>
#include <vector>
#include <string>

using namespace std;

struct DSU {
    vector<int> parent;
    vector<int> size;

    DSU(int n) {
        parent.resize(n + 1);
        size.resize(n + 1, 1);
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

    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (size[a] < size[b]) swap(a, b);
        parent[b] = a;
        size[a] += size[b];
        return true;
    }
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);

    int N;
    if (!(cin >> N)) {
        return 0;
    }

    DSU dsu(N);
    int num_groups = N;

    string command;
    while (getline(cin, command)) {
        if (command.empty()) continue;

        size_t pos1 = command.find(' ');
        string cmd = command.substr(0, pos1);
        if (cmd.empty()) continue;

        if (cmd == "U") {
            long long a, b;
            if (pos1 == string::npos || sscanf(command.c_str() + pos1 + 1, "%lld %lld", &a, &b) != 2) {
                cout << "ERR\n";
                continue;
            }
            if (a < 1 || a > N || b < 1 || b > N) {
                cout << "ERR\n";
                continue;
            }
            if (dsu.unite(a, b)) {
                --num_groups;
            }
        } else if (cmd == "Q") {
            long long a, b;
            if (pos1 == string::npos || sscanf(command.c_str() + pos1 + 1, "%lld %lld", &a, &b) != 2) {
                cout << "ERR\n";
                continue;
            }
            if (a < 1 || a > N || b < 1 || b > N) {
                cout << "ERR\n";
                continue;
            }
            if (dsu.find(a) == dsu.find(b)) {
                cout << "YES\n";
            } else {
                cout << "NO\n";
            }
        } else if (cmd == "S") {
            long long a;
            if (pos1 == string::npos || sscanf(command.c_str() + pos1 + 1, "%lld", &a) != 1) {
                cout << "ERR\n";
                continue;
            }
            if (a < 1 || a > N) {
                cout << "ERR\n";
                continue;
            }
            cout << dsu.size[dsu.find(a)] << '\n';
        } else if (cmd == "C") {
            cout << num_groups << '\n';
        } else {
            cout << "ERR\n";
        }
    }

    return 0;
}
