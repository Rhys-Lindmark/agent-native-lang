import sys
import heapq

def solve():
    input_data = sys.stdin.read().strip().split()
    if not input_data:
        return
    it = iter(input_data)
    N = int(next(it))
    M = int(next(it))
    adj = [[] for _ in range(N+1)]
    for _ in range(M):
        u = int(next(it))
        v = int(next(it))
        w = int(next(it))
        adj[u].append((v, w))
    Q = int(next(it))
    queries = []
    for _ in range(Q):
        s = int(next(it))
        t = int(next(it))
        queries.append((s, t))
    
    MOD = 1000000007
    INF = 10**18
    
    # cache dijkstra results per source
    cache = {}
    
    def dijkstra(s):
        if s in cache:
            return cache[s]
        dist = [INF] * (N+1)
        cnt = [0] * (N+1)
        dist[s] = 0
        cnt[s] = 1
        pq = [(0, s)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    cnt[v] = cnt[u]
                    heapq.heappush(pq, (nd, v))
                elif nd == dist[v]:
                    cnt[v] = (cnt[v] + cnt[u]) % MOD
        cache[s] = (dist, cnt)
        return dist, cnt
    
    out_lines = []
    for s, t in queries:
        if s == t:
            out_lines.append("0 1")
            continue
        dist, cnt = dijkstra(s)
        if dist[t] == INF:
            out_lines.append("-1 0")
        else:
            out_lines.append(f"{dist[t]} {cnt[t]}")
    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    solve()
