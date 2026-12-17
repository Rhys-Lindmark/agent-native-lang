import sys
import heapq

MOD = 1000000007

def main():
    data = sys.stdin.read().strip().split()
    if not data:
        return
    it = iter(data)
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
    
    INF = float('inf')
    
    for s, t in queries:
        if s == t:
            print("0 1")
            continue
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
        if dist[t] == INF:
            print("-1 0")
        else:
            print(dist[t], cnt[t] % MOD)

if __name__ == "__main__":
    main()
