import sys
import heapq

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    idx = 0
    n = data[idx]; idx += 1
    m = data[idx]; idx += 1

    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = data[idx]; v = data[idx+1]; w = data[idx+2]; idx += 3
        adj[u].append((v, w))

    q = data[idx]; idx += 1
    queries = []
    for _ in range(q):
        s = data[idx]; t = data[idx+1]; idx += 2
        queries.append((s, t))

    MOD = 1000000007
    INF = float('inf')

    # Group queries by source to avoid recomputation
    from collections import defaultdict
    by_source = defaultdict(list)
    for i, (s, t) in enumerate(queries):
        by_source[s].append((i, t))

    results = [None] * q

    for s, qlist in by_source.items():
        dist = [INF] * (n + 1)
        cnt = [0] * (n + 1)
        dist[s] = 0
        cnt[s] = 1
        # Dijkstra with path counting
        # We process nodes in order of distance; when a node is finalized,
        # its count is final.
        heap = [(0, s)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    cnt[v] = cnt[u]
                    heapq.heappush(heap, (nd, v))
                elif nd == dist[v]:
                    cnt[v] = (cnt[v] + cnt[u]) % MOD

        for qi, t in qlist:
            if dist[t] == INF:
                results[qi] = "-1 0"
            else:
                results[qi] = f"{dist[t]} {cnt[t] % MOD}"

    sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    main()
