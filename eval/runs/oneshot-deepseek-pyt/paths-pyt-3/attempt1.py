import sys
import heapq

MOD = 1000000007
INF = float('inf')

def solve_query(n, adj, s, t):
    # Dijkstra from s
    dist = [INF] * (n + 1)
    cnt = [0] * (n + 1)
    dist[s] = 0
    cnt[s] = 1
    # heap entries: (dist, node)
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                cnt[v] = cnt[u]
                heapq.heappush(pq, (nd, v))
            elif nd == dist[v]:
                cnt[v] = (cnt[v] + cnt[u]) % MOD
    if dist[t] == INF:
        return (-1, 0)
    return (dist[t], cnt[t] % MOD)

def selftest():
    # Example from task
    n = 4
    adj = [[] for _ in range(n + 1)]
    edges = [(1,2,1),(1,3,1),(2,4,1),(3,4,1),(1,4,3)]
    for u,v,w in edges:
        adj[u].append((v,w))
    assert solve_query(n, adj, 1, 4) == (2, 2)
    assert solve_query(n, adj, 4, 1) == (-1, 0)

    # Self-loop: path from s to itself length 0 count 1
    adj2 = [[] for _ in range(2)]
    adj2[1].append((1, 5))
    assert solve_query(1, adj2, 1, 1) == (0, 1)

    # Parallel edges count as distinct paths
    adj3 = [[] for _ in range(3)]
    adj3[1].append((2, 1))
    adj3[1].append((2, 1))
    assert solve_query(2, adj3, 1, 2) == (1, 2)

    # Parallel edges with different weights: only shortest count
    adj4 = [[] for _ in range(3)]
    adj4[1].append((2, 1))
    adj4[1].append((2, 2))
    assert solve_query(2, adj4, 1, 2) == (1, 1)

    # Combining paths: two shortest paths of same length
    adj5 = [[] for _ in range(4)]
    for u,v,w in [(1,2,1),(1,3,1),(2,4,1),(3,4,1)]:
        adj5[u].append((v,w))
    assert solve_query(3, adj5, 1, 4) == (2, 2)

    # Zero-length path from s to itself when there's also a positive cycle
    adj6 = [[] for _ in range(3)]
    adj6[1].append((2, 1))
    adj6[2].append((1, 1))
    assert solve_query(2, adj6, 1, 1) == (0, 1)

    # Unreachable
    adj7 = [[] for _ in range(3)]
    adj7[1].append((2, 1))
    assert solve_query(3, adj7, 3, 1) == (-1, 0)

    # Modulo behavior with many paths
    # Build a diamond chain: 1 -> {2,3} -> 4, repeated to get many paths
    # Simpler: two parallel edges from 1 to 2, two from 2 to 3 -> 4 paths
    adj8 = [[] for _ in range(4)]
    adj8[1].append((2, 1)); adj8[1].append((2, 1))
    adj8[2].append((3, 1)); adj8[2].append((3, 1))
    d, c = solve_query(3, adj8, 1, 3)
    assert d == 2 and c == 4

    # Self-loop doesn't create shorter path (positive weight)
    adj9 = [[] for _ in range(3)]
    adj9[1].append((1, 1))
    adj9[1].append((2, 1))
    assert solve_query(2, adj9, 1, 2) == (1, 1)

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
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

if __name__ == "__main__":
    main()
