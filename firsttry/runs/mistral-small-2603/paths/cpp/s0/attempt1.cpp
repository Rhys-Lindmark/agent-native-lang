#include <bits/stdc++.h>
using namespace std;
using ll = long long;
const int MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, M;
    cin >> N >> M;

    vector<vector<pair<int, int>>> g(N + 1);
    for (int i = 0; i < M; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].emplace_back(v, w);
    }

    int Q;
    cin >> Q;

    while (Q--) {
        int s, t;
        cin >> s >> t;

        vector<ll> dist(N + 1, -1);
        vector<ll> ways(N + 1, 0);
        dist[s] = 0;
        ways[s] = 1;

        priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
        pq.emplace(0, s);

        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d != dist[u]) continue;
            for (auto [v, w] : g[u]) {
                if (dist[v] == -1 || dist[v] > dist[u] + w) {
                    dist[v] = dist[u] + w;
                    ways[v] = ways[u];
                    pq.emplace(dist[v], v);
                } else if (dist[v] == dist[u] + w) {
                    ways[v] = (ways[v] + ways[u]) % MOD;
                }
            }
        }

        if (dist[t] == -1) {
            cout << "-1 0\n";
        } else {
            cout << dist[t] << ' ' << ways[t] << '\n';
        }
    }

    return 0;
}
