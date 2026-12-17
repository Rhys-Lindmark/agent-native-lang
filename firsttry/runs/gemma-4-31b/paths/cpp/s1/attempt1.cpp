#include <iostream>
#include <vector>
#include <queue>
#include <limits>

using namespace std;

/**
 * Problem: Shortest paths with path counts in a weighted directed graph.
 * Constraints: N <= 3000, M <= 10000, Q <= 10.
 * Weights are positive (1 to 10^9).
 * We use Dijkstra's algorithm for each query.
 */

const long long INF = numeric_limits<long long>::max();
const int MOD = 1000000007;

struct Edge {
    int to;
    int weight;
};

void solve() {
    int N, M;
    if (!(cin >> N >> M)) return;

    vector<vector<Edge>> adj(N + 1);
    for (int i = 0; i < M; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
    }

    int Q;
    cin >> Q;
    while (Q--) {
        int s, t;
        cin >> s >> t;

        if (s == t) {
            cout << "0 1\n";
            continue;
        }

        vector<long long> dist(N + 1, INF);
        vector<int> count(N + 1, 0);
        priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<pair<long long, int>>> pq;

        dist[s] = 0;
        count[s] = 1;
        pq.push({0, s});

        while (!pq.empty()) {
            long long d = pq.top().first;
            int u = pq.top().second;
            pq.pop();

            if (d > dist[u]) continue;
            if (u == t) break; // Optimization: found shortest path to target

            for (auto& edge : adj[u]) {
                int v = edge.to;
                long long weight = edge.weight;

                if (dist[u] + weight < dist[v]) {
                    dist[v] = dist[u] + weight;
                    count[v] = count[u];
                    pq.push({dist[v], v});
                } else if (dist[u] + weight == dist[v]) {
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
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    solve();
    return 0;
}

