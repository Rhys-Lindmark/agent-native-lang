import sys
from heapq import heappush, heappop

MOD = 1000000007
INF = float('inf')

def solve_query(N, adj, s, t):
    """Return (dist, count) from s to t."""
    dist = [INF] * (N + 1)
    cnt = [0] * (N + 1)
    dist[s] = 0
    cnt[s] = 1
    # Dijkstra with path counting
    # We need to handle equal-distance updates carefully.
    # Use a heap; when popping a node, its dist is final.
    heap = [(0, s)]
    while heap:
        d, u = heappop(heap)
        if d > dist[u]:
            continue
        if u == t:
            # Once t is finalized, we can stop (its dist and count final).
            break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                cnt[v] = cnt[u]
                heappush(heap, (nd, v))
            elif nd == dist[v]:
                cnt[v] = (cnt[v] + cnt[u]) % MOD
    if dist[t] == INF:
        return -1, 0
    return dist[t], cnt[t]

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx += 1
    M = int(data[idx]); idx += 1
    adj = [[] for _ in range(N + 1)]
    for _ in range(M):
        u = int(data[idx]); idx += 1
        v = int(data[idx]); idx += 1
        w = int(data[idx]); idx += 1
        adj[u].append((v, w))
    Q = int(data[idx]); idx += 1
    out = []
    for _ in range(Q):
        s = int(data[idx]); idx += 1
        t = int(data[idx]); idx += 1
        d, c = solve_query(N, adj, s, t)
        out.append(f"{d} {c}")
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

def selftest():
    # Rule: simple example
    N = 4
    edges = [(1,2,1),(1,3,1),(2,4,1),(3,4,1),(1,4,3)]
    adj = [[] for _ in range(N+1)]
    for u,v,w in edges:
        adj[u].append((v,w))
    assert solve_query(N, adj, 1, 4) == (2, 2)
    assert solve_query(N, adj, 4, 1) == (-1, 0)

    # Rule: path from s to itself with no edges: length 0, count 1
    N = 3
    adj = [[] for _ in range(N+1)]
    adj[1].append((2, 5))
    assert solve_query(N, adj, 1, 1) == (0, 1)
    assert solve_query(N, adj, 2, 2) == (0, 1)

    # Rule: parallel edges give different paths
    N = 2
    adj = [[] for _ in range(N+1)]
    adj[1].append((2, 3))
    adj[1].append((2, 3))
    adj[1].append((2, 4))
    assert solve_query(N, adj, 1, 2) == (3, 2)

    # Rule: self-loops don't create shorter paths (weight >= 1)
    N = 2
    adj = [[] for _ in range(N+1)]
    adj[1].append((1, 1))
    adj[1].append((2, 5))
    assert solve_query(N, adj, 1, 2) == (5, 1)
    assert solve_query(N, adj, 1, 1) == (0, 1)

    # Rule: multiple equal shortest paths through different nodes
    N = 4
    adj = [[] for _ in range(N+1)]
    adj[1].append((2, 1))
    adj[1].append((3, 1))
    adj[2].append((4, 1))
    adj[3].append((4, 1))
    assert solve_query(N, adj, 1, 4) == (2, 2)

    # Rule: unreachable
    N = 3
    adj = [[] for _ in range(N+1)]
    adj[1].append((2, 1))
    assert solve_query(N, adj, 1, 3) == (-1, 0)

    # Rule: modulo counting (many paths)
    # Build a diamond chain: 2^k paths of equal length.
    # Node layout: start=1, then pairs (a_i, b_i) for i in 1..k, end.
    k = 30
    N = 2 * k + 2
    adj = [[] for _ in range(N+1)]
    # 1 -> a1, 1 -> b1
    a = lambda i: 2*i
    b = lambda i: 2*i + 1
    end = N
    adj[1].append((a(1), 1))
    adj[1].append((b(1), 1))
    for i in range(1, k):
        adj[a(i)].append((a(i+1), 1))
        adj[a(i)].append((b(i+1), 1))
        adj[b(i)].append((a(i+1), 1))
        adj[b(i)].append((b(i+1), 1))
    adj[a(k)].append((end, 1))
    adj[b(k)].append((end, 1))
    d, c = solve_query(N, adj, 1, end)
    assert d == k + 1
    assert c == pow(2, k, MOD)

    # Rule: equal distance updates accumulate count correctly
    # Two paths of length 2 to node 3, then one path to 4
    N = 4
    adj = [[] for _ in range(N+1)]
    adj[1].append((2, 1))
    adj[1].append((3, 1))
    adj[2].append((4, 1))
    adj[3].append((4, 1))
    assert solve_query(N, adj, 1, 4) == (2, 2)

    # Rule: longer path does not overwrite count
    N = 3
    adj = [[] for _ in range(N+1)]
    adj[1].append((2, 1))
    adj[1].append((3, 5))
    adj[2].append((3, 1))
    assert solve_query(N, adj, 1, 3) == (2, 1)

    # Rule: large weights
    N = 2
    adj = [[] for _ in range(N+1)]
    adj[1].append((2, 1000000000))
    assert solve_query(N, adj, 1, 2) == (1000000000, 1)

if __name__ == "__main__":
    selftest()
    main()
