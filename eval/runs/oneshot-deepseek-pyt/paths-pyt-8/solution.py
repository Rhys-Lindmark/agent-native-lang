import sys
import heapq

MOD = 1000000007
INF = 10**18

def dijkstra(N, adj, s):
    dist = [INF] * (N + 1)
    ways = [0] * (N + 1)
    dist[s] = 0
    ways[s] = 1
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                ways[v] = ways[u]
                heapq.heappush(pq, (nd, v))
            elif nd == dist[v]:
                ways[v] = (ways[v] + ways[u]) % MOD
    return dist, ways

def selftest():
    # Test 1: example graph
    N = 4
    edges = [(1,2,1), (1,3,1), (2,4,1), (3,4,1), (1,4,3)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[4] == 2
    assert ways[4] == 2
    dist, ways = dijkstra(N, adj, 4)
    assert dist[1] == INF
    assert ways[1] == 0

    # Test 2: parallel edges
    N = 2
    edges = [(1,2,1), (1,2,1)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[2] == 1
    assert ways[2] == 2

    # Test 3: self-loop
    N = 1
    edges = [(1,1,5)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[1] == 0
    assert ways[1] == 1

    # Test 4: unreachable
    N = 2
    edges = [(1,2,1)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 2)
    assert dist[1] == INF
    assert ways[1] == 0

    # Test 5: multiple paths different lengths
    N = 3
    edges = [(1,2,1), (2,3,1), (1,3,3)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[3] == 2
    assert ways[3] == 1

    # Test 6: s==t case (dijkstra gives 0,1)
    N = 3
    edges = [(1,2,1), (2,3,1), (3,1,1)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[1] == 0
    assert ways[1] == 1

    # Test 7: multiple shortest paths
    N = 4
    edges = [(1,2,1), (1,3,1), (2,4,1), (3,4,1)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[4] == 2
    assert ways[4] == 2

    # Test 8: cycle with positive weights
    N = 3
    edges = [(1,2,1), (2,3,1), (3,1,1)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[3] == 2
    assert ways[3] == 1

    # Test 9: shortest path count with different length edges
    N = 3
    edges = [(1,2,1), (2,3,1), (1,3,2), (1,3,3)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(N, adj, 1)
    assert dist[3] == 2
    assert ways[3] == 2  # 1->2->3 and 1->3 (weight 2)

    # Test 10: empty graph, s==t
    N = 1
    edges = []
    adj = [[] for _ in range(N+1)]
    dist, ways = dijkstra(N, adj, 1)
    assert dist[1] == 0
    assert ways[1] == 1

    print("All selftests passed")

def solve():
    data = sys.stdin.read().split()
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
    out_lines = []
    for _ in range(Q):
        s = int(next(it))
        t = int(next(it))
        if s == t:
            out_lines.append("0 1")
        else:
            dist, ways = dijkstra(N, adj, s)
            if dist[t] == INF:
                out_lines.append("-1 0")
            else:
                out_lines.append(f"{dist[t]} {ways[t]}")
    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    # selftest()  # uncomment if you want to run selftest on every run
    solve()
