import sys
import heapq
from collections import defaultdict

MOD = 1000000007

def main():
    data = sys.stdin.read().split()
    if not data:
        return

    it = iter(data)
    try:
        N = int(next(it)); M = int(next(it))
    except StopIteration:
        return

    graph = [[] for _ in range(N+1)]
    for _ in range(M):
        try:
            u = int(next(it)); v = int(next(it)); w = int(next(it))
        except StopIteration:
            return
        graph[u].append((v, w))

    try:
        Q = int(next(it))
    except StopIteration:
        return

    queries = []
    for _ in range(Q):
        try:
            s = int(next(it)); t = int(next(it))
        except StopIteration:
            return
        queries.append((s, t))

    # Process each query
    for s, t in queries:
        dist = [None] * (N + 1)
        ways = [0] * (N + 1)
        dist[s] = 0
        ways[s] = 1
        heap = [(0, s)]

        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            for v, w in graph[u]:
                new_dist = d + w
                if dist[v] is None or new_dist < dist[v]:
                    dist[v] = new_dist
                    ways[v] = ways[u]
                    heapq.heappush(heap, (new_dist, v))
                elif new_dist == dist[v]:
                    ways[v] = (ways[v] + ways[u]) % MOD

        if dist[t] is None:
            print("-1 0")
        else:
            print(f"{dist[t]} {ways[t]}")

if __name__ == "__main__":
    main()
