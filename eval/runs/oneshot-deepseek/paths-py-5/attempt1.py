import sys
import heapq

MOD = 1_000_000_007


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    it = iter(data)

    n = next(it)
    m = next(it)

    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    q = next(it)
    queries = [(next(it), next(it)) for _ in range(q)]

    # Group queries by source to avoid redundant Dijkstra runs.
    by_source = {}
    for idx, (s, t) in enumerate(queries):
        by_source.setdefault(s, []).append((idx, t))

    answers = [None] * q
    INF = float("inf")

    for s, targets in by_source.items():
        dist = [INF] * (n + 1)
        ways = [0] * (n + 1)
        dist[s] = 0
        ways[s] = 1

        heap = [(0, s)]
        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            wu = ways[u]
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    ways[v] = wu
                    heapq.heappush(heap, (nd, v))
                elif nd == dist[v]:
                    ways[v] = (ways[v] + wu) % MOD

        for idx, t in targets:
            if dist[t] == INF:
                answers[idx] = "-1 0"
            else:
                answers[idx] = f"{dist[t]} {ways[t] % MOD}"

    sys.stdout.write("\n".join(answers) + ("\n" if answers else ""))


if __name__ == "__main__":
    main()
