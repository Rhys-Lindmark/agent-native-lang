import sys
import heapq

MOD = 1000000007

def solve():
    data = sys.stdin.read().split()
    if not data:
        return
    idx = 0
    N = int(data[idx]); idx += 1
    M = int(data[idx]); idx += 1
    adj = [[] for _ in range(N+1)]
    for _ in range(M):
        u = int(data[idx]); idx += 1
        v = int(data[idx]); idx += 1
        w = int(data[idx]); idx += 1
        adj[u].append((v, w))
    Q = int(data[idx]); idx += 1
    queries = []
    for _ in range(Q):
        s = int(data[idx]); idx += 1
        t = int(data[idx]); idx += 1
        queries.append((s, t))
    
    INF = 10**18
    for s, t in queries:
        if s == t:
            print("0 1")
            continue
        dist = [INF] * (N+1)
        count = [0] * (N+1)
        dist[s] = 0
        count[s] = 1
        heap = [(0, s)]
        done = [False] * (N+1)
        while heap:
            d, u = heapq.heappop(heap)
            if done[u]:
                continue
            done[u] = True
            for v, w in adj[u]:
                if done[v]:
                    continue
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    count[v] = count[u]
                    heapq.heappush(heap, (nd, v))
                elif nd == dist[v]:
                    count[v] = (count[v] + count[u]) % MOD
        if dist[t] == INF:
            print("-1 0")
        else:
            print(dist[t], count[t])

if __name__ == "__main__":
    solve()
