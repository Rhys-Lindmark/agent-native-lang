import sys
import heapq

MOD = 1000000007

def dijkstra(n, adj, s):
    INF = float('inf')
    dist = [INF] * (n + 1)
    cnt = [0] * (n + 1)
    dist[s] = 0
    cnt[s] = 1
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
    return dist, cnt


def solve_query(n, adj, s, t):
    dist, cnt = dijkstra(n, adj, s)
    if dist[t] == float('inf'):
        return -1, 0
    return dist[t], cnt[t] % MOD


def selftest():
    # Example from task
    n = 4
    adj = [[] for _ in range(n + 1)]
    edges = [(1, 2, 1), (1, 3, 1), (2, 4, 1), (3, 4, 1), (1, 4, 3)]
    for u, v, w in edges:
        adj[u].append((v, w))
    assert solve_query(n, adj, 1, 4) == (2, 2)
    assert solve_query(n, adj, 4, 1) == (-1, 0)

    # Self path
    assert solve_query(n, adj, 1, 1) == (0, 1)

    # Parallel edges count as distinct paths
    n2 = 2
    adj2 = [[] for _ in range(n2 + 1)]
    adj2[1].append((2, 5))
    adj2[1].append((2, 5))
    assert solve_query(n2, adj2, 1, 2) == (5, 2)

    # Self-loop does not create new shortest paths to itself (0-length path only)
    n3 = 2
    adj3 = [[] for _ in range(n3 + 1)]
    adj3[1].append((1, 3))
    adj3[1].append((2, 1))
    assert solve_query(n3, adj3, 1, 1) == (0, 1)
    assert solve_query(n3, adj3, 1, 2) == (1, 1)

    # Multiple shortest path combinations
    n4 = 4
    adj4 = [[] for _ in range(n4 + 1)]
    e4 = [(1, 2, 1), (1, 3, 1), (2, 4, 1), (3, 4, 1), (2, 3, 1)]
    for u, v, w in e4:
        adj4[u].append((v, w))
    assert solve_query(n4, adj4, 1, 4) == (2, 2)

    # Modulo counting: two distinct shortest paths of length 2
    n5 = 3
    adj5 = [[] for _ in range(n5 + 1)]
    adj5[1].append((2, 1))
    adj5[2].append((3, 1))
    adj5[1].append((3, 2))
    assert solve_query(n5, adj5, 1, 3) == (2, 2)

    # Unreachable
    n6 = 3
    adj6 = [[] for _ in range(n6 + 1)]
    adj6[1].append((2, 1))
    assert solve_query(n6, adj6, 1, 3) == (-1, 0)

    # Weighted larger
    n7 = 5
    adj7 = [[] for _ in range(n7 + 1)]
    e7 = [(1, 2, 10), (2, 5, 10), (1, 3, 5), (3, 4, 5), (4, 5, 10), (1, 5, 30)]
    for u, v, w in e7:
        adj7[u].append((v, w))
    # Paths: 1-2-5 = 20, 1-3-4-5 = 20, 1-5 = 30
    assert solve_query(n7, adj7, 1, 5) == (20, 2)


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
        if d == -1:
            out.append("-1 0")
        else:
            out.append(f"{d} {c}")
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    selftest()
    main()
