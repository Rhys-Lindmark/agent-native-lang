#include <cstdio>
#include <vector>
#include <queue>
#include <cstdint>
#include <algorithm>

using namespace std;

const long long INF = (long long)4e18;
const long long MOD = 1000000007LL;

int main() {
    int N, M;
    if (scanf("%d %d", &N, &M) != 2) return 0;

    vector<vector<pair<int,long long>>> adj(N + 1);
    for (int i = 0; i < M; ++i) {
        int u, v;
        long long w;
        scanf("%d %d %lld", &u, &v, &w);
        adj[u].push_back({v, w});
    }

    int Q;
    scanf("%d", &Q);

    vector<long long> dist(N + 1);
    vector<long long> cnt(N + 1);
    vector<char> done(N + 1);

    for (int qi = 0; qi < Q; ++qi) {
        int s, t;
        scanf("%d %d", &s, &t);

        for (int i = 1; i <= N; ++i) {
            dist[i] = INF;
            cnt[i] = 0;
            done[i] = 0;
        }

        dist[s] = 0;
        cnt[s] = 1;

        // Dijkstra with path counting
        priority_queue<pair<long long,int>, vector<pair<long long,int>>, greater<pair<long long,int>>> pq;
        pq.push({0, s});

        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (done[u]) continue;
            if (d > dist[u]) continue;
            done[u] = 1;

            for (auto &e : adj[u]) {
                int v = e.first;
                long long w = e.second;
                long long nd = dist[u] + w;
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
            printf("-1 0\n");
        } else {
            printf("%lld %lld\n", dist[t], cnt[t] % MOD);
        }
    }

    return 0;
}
