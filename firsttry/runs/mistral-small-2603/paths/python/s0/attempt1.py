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
        n = int(next(it)); m = int(next(it))
    except StopIteration:
        return

    graph = [[] for _ in range(n+1)]
    for _ in range(m):
        try:
            u = int(next(it)); v = int(next(it)); w = int(next(it))
        except StopIteration:
            break
        graph[u].append((v, w))

    try:
        q = int(next(it))
    except StopIteration:
        return

    queries = []
    for _ in range(q):
        try:
            s = int(next(it)); t = int(next(it))
        except StopIteration:
            break
        queries.append((s, t))

    # Dijkstra for each query
    results = []
    for s, t in queries:
        if s == t:
            results.append("0 1")
            continue

        INF = 10**18
        dist = [INF] * (n+1)
        ways = [0] * (n+1)
        dist[s] = 0
        ways[s] = 1

        heap = [(0, s)]
        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            for v, w in graph[u]:
                new_dist = d + w
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    ways[v] = ways[u]
                    heapq.heappush(heap, (new_dist, v))
                elif new_dist == dist[v]:
                    ways[v] = (ways[v] + ways[u]) % MOD

        if dist[t] == INF:
            results.append("-1 0")
        else:
            results.append(f"{dist[t]} {ways[t] % MOD}")

    print("\n".join(results))

if __name__ == "__main__":
    main()
