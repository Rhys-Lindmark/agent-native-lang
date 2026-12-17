import sys
import heapq

MOD = 1000000007
INF = 10**30

def dijkstra(n, adj, s):
    dist = [INF] * (n+1)
    count = [0] * (n+1)
    dist[s] = 0
    count[s] = 1
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                count[v] = count[u]
                heapq.heappush(pq, (nd, v))
            elif nd == dist[v]:
                count[v] = (count[v] + count[u]) % MOD
    return dist, count

def solve():
    data = sys.stdin.read().strip().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    m = int(next(it))
    adj = [[] for _ in range(n+1)]
    for _ in range(m):
        u = int(next(it))
        v = int(next(it))
        w = int(next(it))
        adj[u].append((v, w))
    q = int(next(it))
    out_lines = []
    for _ in range(q):
        s = int(next(it))
        t = int(next(it))
        dist, count = dijkstra(n, adj, s)
        if dist[t] == INF:
            out_lines.append("-1 0")
        else:
            out_lines.append(f"{dist[t]} {count[t]}")
    sys.stdout.write("\n".join(out_lines))

def selftest():
    # Test 1: simple example
    n = 4
    adj = [[] for _ in range(n+1)]
    edges = [(1,2,1), (1,3,1), (2,4,1), (3,4,1), (1,4,3)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, count = dijkstra(n, adj, 1)
    assert dist[4] == 2
    assert count[4] == 2
    dist, count = dijkstra(n, adj, 4)
    assert dist[1] == INF
    assert count[1] == 0

    # Test 2: parallel edges
    n = 2
    adj = [[] for _ in range(n+1)]
    adj[1].append((2,1))
    adj[1].append((2,1))
    dist, count = dijkstra(n, adj, 1)
    assert dist[2] == 1
    assert count[2] == 2

    # Test 3: self-loop
    n = 2
    adj = [[] for _ in range(n+1)]
    adj[1].append((1,5))
    adj[1].append((2,1))
    dist, count = dijkstra(n, adj, 1)
    assert dist[2] == 1
    assert count[2] == 1

    # Test 4: s==t
    n = 1
    adj = [[] for _ in range(n+1)]
    dist, count = dijkstra(n, adj, 1)
    assert dist[1] == 0
    assert count[1] == 1

    # Test 5: multiple shortest paths with different lengths
    # 1->2->3 weight 2, plus two parallel 1->3 weight 2 => 3 paths total
    n = 3
    adj = [[] for _ in range(n+1)]
    adj[1].append((2,1))
    adj[2].append((3,1))
    adj[1].append((3,2))
    adj[1].append((3,2))
    dist, count = dijkstra(n, adj, 1)
    assert dist[3] == 2
    assert count[3] == 3

    # Test 6: unreachable
    n = 3
    adj = [[] for _ in range(n+1)]
    adj[1].append((2,1))
    dist, count = dijkstra(n, adj, 1)
    assert dist[3] == INF
    assert count[3] == 0

    # Test 7: modulo check
    # 1->2 weight 1 (two parallel), 2->3 weight 1 (two parallel) => 4 paths
    n = 3
    adj = [[] for _ in range(n+1)]
    adj[1].append((2,1))
    adj[1].append((2,1))
    adj[2].append((3,1))
    adj[2].append((3,1))
    dist, count = dijkstra(n, adj, 1)
    assert dist[3] == 2
    assert count[3] == 4

if __name__ == "__main__":
    selftest()
    solve()
