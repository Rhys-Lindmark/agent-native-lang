import sys
import heapq

MOD = 1000000007

def dijkstra(n, adj, s):
    INF = 10**18
    dist = [INF] * (n + 1)
    ways = [0] * (n + 1)
    dist[s] = 0
    ways[s] = 1
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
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

def solve():
    data = sys.stdin.read().strip().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    m = int(next(it))
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = int(next(it))
        v = int(next(it))
        w = int(next(it))
        adj[u].append((v, w))
    q = int(next(it))
    queries = []
    for _ in range(q):
        s = int(next(it))
        t = int(next(it))
        queries.append((s, t))
    # cache results per source
    cache = {}
    out_lines = []
    for s, t in queries:
        if s not in cache:
            cache[s] = dijkstra(n, adj, s)
        dist, ways = cache[s]
        if dist[t] == 10**18:
            out_lines.append("-1 0")
        else:
            out_lines.append(f"{dist[t]} {ways[t]}")
    sys.stdout.write("\n".join(out_lines))

def selftest():
    # Test 1: simple graph
    n = 4
    adj = [[] for _ in range(n + 1)]
    edges = [(1,2,1), (1,3,1), (2,4,1), (3,4,1), (1,4,3)]
    for u,v,w in edges:
        adj[u].append((v,w))
    dist, ways = dijkstra(n, adj, 1)
    assert dist[4] == 2
    assert ways[4] == 2
    assert dist[1] == 0
    assert ways[1] == 1
    # unreachable
    dist2, ways2 = dijkstra(n, adj, 4)
    assert dist2[1] == 10**18
    assert ways2[1] == 0
    # parallel edges
    adj2 = [[] for _ in range(3)]
    adj2[1].append((2,1))
    adj2[1].append((2,1))
    dist3, ways3 = dijkstra(2, adj2, 1)
    assert dist3[2] == 1
    assert ways3[2] == 2
    # self-loop
    adj3 = [[] for _ in range(3)]
    adj3[1].append((1,1))
    adj3[1].append((2,1))
    dist4, ways4 = dijkstra(2, adj3, 1)
    assert dist4[1] == 0  # self-loop doesn't improve
    assert ways4[1] == 1
    assert dist4[2] == 1
    assert ways4[2] == 1
    # multiple paths same length
    adj4 = [[] for _ in range(5)]
    adj4[1].append((2,1))
    adj4[1].append((3,1))
    adj4[2].append((4,1))
    adj4[3].append((4,1))
    dist5, ways5 = dijkstra(4, adj4, 1)
    assert dist5[4] == 2
    assert ways5[4] == 2
    # zero weight? weights >=1 so ignore
    # test modulo: not easy to test huge counts, but we can trust
    print("selftest passed")

if __name__ == "__main__":
    selftest()
    solve()
