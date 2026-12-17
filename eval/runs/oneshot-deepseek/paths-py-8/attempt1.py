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
        adj[u].append((v,w))
    Q = int(next(it))
    queries = []
    for _ in range(Q):
        s = int(next(it))
        t = int(next(it))
        queries.append((s,t))
    
    MOD = 1000000007
    INF = 10**18
    
    for s,t in queries:
        # Dijkstra
        dist = [INF]*(N+1)
        dist[s] = 0
        pq = [(0,s)]
        while pq:
            d,u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v,w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(pq, (nd,v))
        if dist[t] == INF:
            print("-1 0")
            continue
        # count paths
        nodes = [i for i in range(1,N+1) if dist[i] != INF]
        nodes.sort(key=lambda x: dist[x])
        ways = [0]*(N+1)
        ways[s] = 1
        for u in nodes:
            if ways[u] == 0:
                continue
            du = dist[u]
            wu = ways[u]
            for v,w in adj[u]:
                if du + w == dist[v]:
                    ways[v] = (ways[v] + wu) % MOD
        print(dist[t], ways[t])

if __name__ == "__main__":
    solve()
