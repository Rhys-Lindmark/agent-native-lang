#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, M;
    if (!(cin >> N >> M)) return 0;

    vector<vector<pair<int, long long>>> adj(N + 1);
    for (int i = 0; i < M; i++) {
        int u, v;
        long long w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
    }

    int Q;
    cin >> Q;
    const long long MOD = 1000000007LL;
    const long long INF = LLONG_MAX;

    while (Q--) {
        int s, t;
        cin >> s >> t;

        vector<long long> dist(N + 1, INF);
        vector<long long> cnt(N + 1, 0);
        // priority queue: (dist, node)
        priority_queue<pair<long long,int>, vector<pair<long long,int>>, greater<>> pq;

        dist[s] = 0;
        cnt[s] = 1;
        pq.push({0, s});

        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d > dist[u]) continue;

            for (auto &[v, w] : adj[u]) {
                long long nd = d + w;
                if (nd < dist[v]) {
                    dist[v] = nd;
                    cnt[v] = cnt[u];
                    pq.push({nd, v});
                } else if (nd == dist[v]) {
                    cnt[v] = (cnt[v] + cnt[u]) % MOD;
                }
            }
        }

        if (dist[t] == INF) {
            cout << "-1 0\n";
        } else {
            cout << dist[t] << " " << cnt[t] % MOD << "\n";
        }
    }

    return 0;
}
