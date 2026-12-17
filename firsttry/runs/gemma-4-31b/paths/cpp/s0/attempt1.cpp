#include <iostream>
#include <vector>
#include <queue>
#include <limits>

using namespace std;

/**
 * Problem: Shortest paths and the number of shortest paths in a weighted directed graph.
 * Constraints: N <= 3000, M <= 10000, Q <= 10.
 * Weights are positive (1 to 10^9).
 * Modulo: 1000000007.
 * 
 * Since the weights are positive and N is relatively small, Dijkstra's algorithm is appropriate.
 * Because Q is small (up to 10), we can run Dijkstra from each source 's' independently.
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

        if (s < 1 || s > N || t < 1 || t > N) {
            cout << "-1 0" << endl;
            continue;
        }

        vector<long long> dist(N + 1, INF);
        vector<int> count(N + 1, 0);
        
        // Priority queue stores {distance, node}
        priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<pair<long long, int>>> pq;

        dist[s] = 0;
        count[s] = 1;
        pq.push({0, s});

        while (!pq.empty()) {
            long long d = pq.top().first;
            int u = pq.top().second;
            pq.pop();

            if (d > dist[u]) continue;

            for (auto& edge : adj[u]) {
                int v = edge.to;
                int w = edge.weight;

                if (dist[u] + w < dist[v]) {
                    dist[v] = dist[u] + w;
                    count[v] = count[u];
                    pq.push({dist[v], v});
                } else if (dist[u] + w == dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] == INF) {
            cout << "-1 0" << endl;
        } else {
            cout << dist[t] << " " << count[t] << endl;
        }
    }
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    solve();
    return 0;
}

