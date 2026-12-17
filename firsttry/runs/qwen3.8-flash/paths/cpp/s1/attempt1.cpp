#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;
const long long INF = (long long)4e18;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, M;
    if (!(cin >> N >> M)) return 0;

    vector<vector<pair<int, long long>>> adj(N + 1);
    for (int i = 0; i < M; ++i) {
        int u, v;
        long long w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
    }

    int Q;
    cin >> Q;

    while (Q--) {
        int s, t;
        cin >> s >> t;

        // Dijkstra from s
        vector<long long> dist(N + 1, INF);
        vector<long long> count(N + 1, 0);

        using P = pair<long long, int>;
        priority_queue<P, vector<P>, greater<P>> pq;

        dist[s] = 0;
        count[s] = 1;
        pq.push({0, s});

        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();

            if (d > dist[u]) continue;

            for (auto& [v, w] : adj[u]) {
                long long nd = d + w;
                if (nd < dist[v]) {
                    dist[v] = nd;
                    count[v] = count[u];
                    pq.push({nd, v});
                } else if (nd == dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] == INF) {
            cout << "-1 0\n";
        } else {
            cout << dist[t] << " " << count[t] % MOD << "\n";
        }
    }

    return 0;
}
