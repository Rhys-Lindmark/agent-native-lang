import sys
from heapq import heappush, heappop

MOD = 1000000007
INF = float('inf')


def solve_query(n, adj, s, t):
    """Dijkstra with path counting. Returns (dist, count) or (-1, 0)."""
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
        return (-1, 0)
    return (dist[t], cnt[t] % MOD)


def selftest():
    # Basic example
    n = 4
    adj = [[] for _ in range(n + 1)]
    edges = [(1, 2, 1), (1, 3, 1), (2, 4, 1), (3, 4, 1), (1, 4, 3)]
    for u, v, w in edges:
        adj[u].append((v, w))
    assert solve_query(n, adj, 1, 4) == (2, 2)
    assert solve_query(n, adj, 4, 1) == (-1, 0)

    # s == t: zero-length path, count 1
    assert solve_query(n, adj, 2, 2) == (0, 1)

    # Parallel edges give distinct paths
    n2 = 2
    adj2 = [[] for _ in range(n2 + 1)]
    adj2[1].append((2, 5))
    adj2[1].append((2, 5))
    assert solve_query(n2, adj2, 1, 2) == (5, 2)

    # Self-loop should not affect shortest path from s to s
    adj2[1].append((1, 1))
    assert solve_query(n2, adj2, 1, 1) == (0, 1)

    # Count modulo: many paths
    n3 = 3
    adj3 = [[] for _ in range(n3 + 1)]
    # two parallel edges 1->2, two parallel 2->3 => 4 paths
    adj3[1].append((2, 1))
    adj3[1].append((2, 1))
    adj3[2].append((3, 1))
    adj3[2].append((3, 1))
    assert solve_query(n3, adj3, 1, 3) == (2, 4)

    # Unreachable
    adj3[3].append((1, 1))
    assert solve_query(n3, adj3, 3, 1) == (1, 1)
    assert solve_query(n3, adj3, 1, 1) == (0, 1)

    # Different weights, longer but more paths
    n4 = 3
    adj4 = [[] for _ in range(n4 + 1)]
    adj4[1].append((2, 1))
    adj4[2].append((3, 1))
    adj4[1].append((3, 5))
    assert solve_query(n4, adj4, 1, 3) == (2, 1)

    # Equal-length alternative paths
    adj4[1].append((3, 2))
    # 1->2->3 = 2, 1->3 = 2 => 2 paths
    assert solve_query(n4, adj4, 1, 3) == (2, 2)

    # Zero-weight? weights >=1, so no issue

    # Large weights
    n5 = 2
    adj5 = [[] for _ in range(n5 + 1)]
    adj5[1].append((2, 1000000000))
    assert solve_query(n5, adj5, 1, 2) == (1000000000, 1)


def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    m = int(data[idx]); idx += 1
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = int(data[idx]); idx += 1
        v = int(data[idx]); idx += 1
        w = int(data[idx]); idx += 1
        adj[u].append((v, w))
    q = int(data[idx]); idx += 1
    out = []
    for _ in range(q):
        s = int(data[idx]); idx += 1
        t = int(data[idx]); idx += 1
        d, c = solve_query(n, adj, s, t)
        out.append(f"{d} {c}")
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
