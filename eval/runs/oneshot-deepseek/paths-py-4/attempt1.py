import sys
import heapq

MOD = 1000000007
INF = 10**18

def solve():
    data = sys.stdin.read().split()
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
    
    for s, t in queries:
        # Dijkstra
        dist = [INF] * (N+1)
        dist[s] = 0
        pq = [(0, s)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        
        if dist[t] == INF:
            print("-1 0")
            continue
        
        # Sort reachable nodes by distance
        nodes = [i for i in range(1, N+1) if dist[i] < INF]
        nodes.sort(key=lambda x: dist[x])
        
        count = [0] * (N+1)
        count[s] = 1
        
        for u in nodes:
            if count[u] == 0:
                continue
            du = dist[u]
            cu = count[u]
            for v, w in adj[u]:
                if du + w == dist[v]:
                    count[v] = (count[v] + cu) % MOD
        
        print(dist[t], count[t])

if __name__ == "__main__":
    solve()
