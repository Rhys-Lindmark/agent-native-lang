#include <bits/stdc++.h>
using namespace std;

const long long INF = LLONG_MAX / 4;
const int MOD = 1000000007;

struct Edge {
    int to;
    long long w;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, M;
    if (!(cin >> N >> M)) return 0;

    vector<vector<Edge>> adj(N + 1);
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
        vector<int> count(N + 1, 0);
        dist[s] = 0;
        count[s] = 1;

        // Priority queue: (distance, node)
        using P = pair<long long, int>;
        priority_queue<P, vector<P>, greater<P>> pq;
        pq.push({0, s});

        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();

            if (d > dist[u]) continue;

            for (const auto& e : adj[u]) {
                int v = e.to;
                long long nd = d + e.w;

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
            cout << dist[t] << " " << count[t] << "\n";
        }
    }

    return 0;
}
