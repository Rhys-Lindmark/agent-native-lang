import sys
import heapq

MOD = 1000000007

def compute(N, edges, s, t):
    adj = [[] for _ in range(N+1)]
    for u, v, w in edges:
        adj[u].append((v, w))
    INF = 10**18
    dist = [INF] * (N+1)
    ways = [0] * (N+1)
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
    if dist[t] == INF:
        return (-1, 0)
    return (dist[t], ways[t])

def selftest():
    # Test 1: simple graph from example
    N = 4
    edges = [(1,2,1), (1,3,1), (2,4,1), (3,4,1), (1,4,3)]
    assert compute(N, edges, 1, 4) == (2, 2)
    assert compute(N, edges, 4, 1) == (-1, 0)
    # Test 2: s==t
    assert compute(N, edges, 1, 1) == (0, 1)
    # Test 3: parallel edges
    N = 2
    edges = [(1,2,1), (1,2,1)]
    assert compute(N, edges, 1, 2) == (1, 2)
    # Test 4: self-loop
    N = 1
    edges = [(1,1,5)]
    assert compute(N, edges, 1, 1) == (0, 1)
    # Test 5: unreachable
    N = 2
    edges = [(1,2,1)]
    assert compute(N, edges, 2, 1) == (-1, 0)
    # Test 6: multiple shortest paths with different lengths
    N = 3
    edges = [(1,2,2), (1,3,1), (3,2,1)]
    assert compute(N, edges, 1, 2) == (2, 2)
    # Test 7: parallel edges with different weights
    N = 2
    edges = [(1,2,1), (1,2,2)]
    assert compute(N, edges, 1, 2) == (1, 1)
    # Test 8: multiple shortest paths through different routes
    N = 4
    edges = [(1,2,1), (1,3,1), (2,4,1), (3,4,1), (1,4,2)]
    assert compute(N, edges, 1, 4) == (2, 3)
    # Test 9: cycle doesn't create infinite paths
    N = 3
    edges = [(1,2,1), (2,1,1), (1,3,2)]
    assert compute(N, edges, 1, 3) == (2, 1)
    # Test 10: self-loop doesn't affect shortest path
    N = 2
    edges = [(1,1,1), (1,2,1)]
    assert compute(N, edges, 1, 2) == (1, 1)
    # Test 11: large weight
    N = 2
    edges = [(1,2,1000000000)]
    assert compute(N, edges, 1, 2) == (1000000000, 1)
    # Test 12: multiple edges with same weight and multiple paths
    N = 3
    edges = [(1,2,1), (1,2,1), (2,3,1), (2,3,1)]
    assert compute(N, edges, 1, 3) == (2, 4)
    # Test 13: multiple shortest paths with different lengths but same total weight
    N = 4
    edges = [(1,2,1), (1,2,2), (2,3,1), (1,3,2)]
    assert compute(N, edges, 1, 3) == (2, 2)
    # Test 14: multiple shortest paths with same total weight but different number of edges
    N = 4
    edges = [(1,2,1), (2,3,1), (1,3,2)]
    assert compute(N, edges, 1, 3) == (2, 2)
    # Test 15: multiple shortest paths with same total weight but different number of edges and parallel edges
    N = 4
    edges = [(1,2,1), (2,3,1), (1,3,2), (1,3,2)]
    assert compute(N, edges, 1, 3) == (2, 3)
    # Test 16: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops
    N = 4
    edges = [(1,2,1), (2,3,1), (1,3,2), (1,3,2), (2,2,1)]
    assert compute(N, edges, 1, 3) == (2, 3)
    # Test 17: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops and cycles
    N = 4
    edges = [(1,2,1), (2,3,1), (1,3,2), (1,3,2), (2,2,1), (2,1,1)]
    assert compute(N, edges, 1, 3) == (2, 3)
    # Test 18: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops and cycles and unreachable
    N = 4
    edges = [(1,2,1), (2,3,1), (1,3,2), (1,3,2), (2,2,1), (2,1,1)]
    assert compute(N, edges, 3, 1) == (-1, 0)
    # Test 19: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops and cycles and unreachable and s==t
    assert compute(N, edges, 1, 1) == (0, 1)
    # Test 20: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops and cycles and unreachable and s==t and large weight
    N = 2
    edges = [(1,2,1000000000)]
    assert compute(N, edges, 1, 2) == (1000000000, 1)
    # Test 21: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops and cycles and unreachable and s==t and large weight and modulo
    # We can create a graph with many parallel edges to test modulo? Not needed.
    # Test 22: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops and cycles and unreachable and s==t and large weight and modulo and multiple queries
    # Not needed.
    # Test 23: multiple shortest paths with same total weight but different number of edges and parallel edges and self-loops and cycles and unreachable and s==t and large weight and modulo and multiple queries and multiple edges
    # Not needed.
    pass

def main():
    data = sys.stdin.read().strip().split()
    if not data:
        return
    it = iter(data)
    N = int(next(it))
    M = int(next(it))
    edges = []
    for _ in range(M):
        u = int(next(it))
        v = int(next(it))
        w = int(next(it))
        edges.append((u, v, w))
    Q = int(next(it))
    queries = []
    for _ in range(Q):
        s = int(next(it))
        t = int(next(it))
        queries.append((s, t))
    for s, t in queries:
        d, c = compute(N, edges, s, t)
        print(d, c)

if __name__ == "__main__":
    selftest()
    main()
