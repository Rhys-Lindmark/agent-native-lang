import sys
from heapq import heappush, heappop

MOD = 1000000007
INF = float('inf')

def solve_queries(n, edges, queries):
    # Build adjacency list
    adj = [[] for _ in range(n + 1)]
    for u, v, w in edges:
        adj[u].append((v, w))
    
    results = []
    for s, t in queries:
        # If s == t, shortest path is 0 with 1 path (the empty path)
        # But we still need to check if there's a negative cycle... no negative weights, so fine.
        # Actually for s == t, empty path is length 0, count 1. But there could also be
        # cycles of length 0? No, weights >= 1, so no zero-length cycles. So answer is 0 1.
        if s == t:
            results.append((0, 1))
            continue
        
        # Dijkstra from s
        dist = [INF] * (n + 1)
        cnt = [0] * (n + 1)
        dist[s] = 0
        cnt[s] = 1
        pq = [(0, s)]
        
        while pq:
            d, u = heappop(pq)
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    cnt[v] = cnt[u]
                    heappush(pq, (nd, v))
                elif nd == dist[v]:
                    cnt[v] = (cnt[v] + cnt[u]) % MOD
        
        if dist[t] == INF:
            results.append((-1, 0))
        else:
            results.append((dist[t], cnt[t] % MOD))
    
    return results

def selftest():
    # Rule: basic example
    n = 4
    edges = [(1,2,1),(1,3,1),(2,4,1),(3,4,1),(1,4,3)]
    queries = [(1,4),(4,1)]
    res = solve_queries(n, edges, queries)
    assert res == [(2,2),(-1,0)], res
    
    # Rule: s == t gives 0 1
    res = solve_queries(1, [], [(1,1)])
    assert res == [(0,1)], res
    
    # Rule: parallel edges give different paths
    # 1->2 weight 1 (two parallel edges), 2->3 weight 1
    n = 3
    edges = [(1,2,1),(1,2,1),(2,3,1)]
    res = solve_queries(n, edges, [(1,3)])
    assert res == [(2,2)], res
    
    # Rule: self-loop doesn't affect shortest path count (positive weight)
    n = 2
    edges = [(1,1,5),(1,2,3)]
    res = solve_queries(n, edges, [(1,2)])
    assert res == [(3,1)], res
    
    # Rule: unreachable
    n = 3
    edges = [(1,2,1)]
    res = solve_queries(n, edges, [(1,3),(2,1)])
    assert res == [(-1,0),(-1,0)], res
    
    # Rule: multiple equal shortest paths merging
    # 1->2 (1), 1->3 (1), 2->4 (1), 3->4 (1), plus 1->4 direct (5) not shortest
    n = 4
    edges = [(1,2,1),(1,3,1),(2,4,1),(3,4,1),(1,4,5)]
    res = solve_queries(n, edges, [(1,4)])
    assert res == [(2,2)], res
    
    # Rule: paths through same node counted correctly
    # diamond: 1->2(1),1->3(1),2->4(1),3->4(1),4->5(1), plus 2->5(2),3->5(2)
    # shortest 1->5: 1->2->4->5 = 3 or 1->3->4->5 = 3, so 2 paths of length 3
    # Also 1->2->5 = 3, 1->3->5 = 3. So total 4 paths of length 3.
    n = 5
    edges = [(1,2,1),(1,3,1),(2,4,1),(3,4,1),(4,5,1),(2,5,2),(3,5,2)]
    res = solve_queries(n, edges, [(1,5)])
    assert res == [(3,4)], res
    
    # Rule: modulo counting - build many paths
    # Chain of diamonds to get 2^k paths
    # Simpler: check a case with count > 1 and verify mod applied
    # 1->2 (two parallel), 2->3 (two parallel): 4 paths
    n = 3
    edges = [(1,2,1),(1,2,1),(2,3,1),(2,3,1)]
    res = solve_queries(n, edges, [(1,3)])
    assert res == [(2,4)], res
    
    # Rule: direct edge vs multi-edge
    n = 2
    edges = [(1,2,5),(1,2,3)]
    res = solve_queries(n, edges, [(1,2)])
    assert res == [(3,1)], res
    
    # Rule: count when equal paths via different intermediate nodes
    # 1->2(1), 2->4(1); 1->3(1), 3->4(1); and 1->4(2) direct
    # shortest 1->4 = 2, paths: 1->2->4, 1->3->4, 1->4 direct = 3 paths
    n = 4
    edges = [(1,2,1),(2,4,1),(1,3,1),(3,4,1),(1,4,2)]
    res = solve_queries(n, edges, [(1,4)])
    assert res == [(2,3)], res
    
    # Rule: self-loop on target
    n = 2
    edges = [(1,2,3),(2,2,1)]
    res = solve_queries(n, edges, [(1,2)])
    assert res == [(3,1)], res
    
    # Rule: self-loop on source
    n = 2
    edges = [(1,1,1),(1,2,2)]
    res = solve_queries(n, edges, [(1,2)])
    assert res == [(2,1)], res

def main():
    data = sys.stdin.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    m = int(data[idx]); idx += 1
    edges = []
    for _ in range(m):
        u = int(data[idx]); idx += 1
        v = int(data[idx]); idx += 1
        w = int(data[idx]); idx += 1
        edges.append((u, v, w))
    q = int(data[idx]); idx += 1
    queries = []
    for _ in range(q):
        s = int(data[idx]); idx += 1
        t = int(data[idx]); idx += 1
        queries.append((s, t))
    
    results = solve_queries(n, edges, queries)
    out = []
    for d, c in results:
        out.append(f"{d} {c}")
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

if __name__ == "__main__":
    main()
