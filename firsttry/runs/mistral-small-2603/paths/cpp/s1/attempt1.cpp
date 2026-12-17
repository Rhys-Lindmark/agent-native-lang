#include <bits/stdc++.h>
using namespace std;
using ll = long long;

constexpr int MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, M;
    if (!(cin >> N >> M)) return 0;

    vector<vector<pair<int, int>>> adj(N + 1);
    for (int i = 0; i < M; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        adj[u].emplace_back(v, w);
    }

    int Q;
    cin >> Q;
    while (Q--) {
        int s, t;
        cin >> s >> t;

        vector<ll> dist(N + 1, LLONG_MAX);
        vector<ll> count(N + 1, 0);
        dist[s] = 0;
        count[s] = 1;

        priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;
        pq.emplace(0, s);

        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d != dist[u]) continue;

            for (auto [v, w] : adj[u]) {
                ll nd = d + w;
                if (nd < dist[v]) {
                    dist[v] = nd;
                    count[v] = count[u];
                    pq.emplace(nd, v);
                } else if (nd == dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] == LLONG_MAX) {
            cout << "-1 0\n";
        } else {
            cout << dist[t] << ' ' << count[t] << '\n';
        }
    }

    return 0;
}
