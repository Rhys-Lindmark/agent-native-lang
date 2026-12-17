import sys
import heapq

MOD = 1000000007

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    try:
        N = int(next(it))
        M = int(next(it))
    except StopIteration:
        return

    adj = [[] for _ in range(N + 1)]
    for _ in range(M):
        u = int(next(it)); v = int(next(it)); w = int(next(it))
        adj[u].append((v, w))

    Q = int(next(it))
    queries = []
    for _ in range(Q):
        s = int(next(it)); t = int(next(it))
        queries.append((s, t))

    out_lines = []
    INF = float('inf')

    # Cache results per source
    cache = {}

    for s, t in queries:
        if s not in cache:
            # Dijkstra from s
            dist = [INF] * (N + 1)
            cnt = [0] * (N + 1)
            dist[s] = 0
            cnt[s] = 1
            # heap entries: (dist, node)
            heap = [(0, s)]
            while heap:
                d, u = heapq.heappop(heap)
                if d > dist[u]:
                    continue
                # If d == dist[u], we might still need to propagate counts
                # But standard Dijkstra: process when popped first time with final dist
                # However parallel edges and equal distances require care.
                # We'll handle by allowing reprocessing when d == dist[u] and cnt updated.
                # Simpler: use a "settled" flag approach with count propagation.
                # Actually we can use the standard approach: when popping, if d > dist[u] skip.
                # If d == dist[u], we can relax outgoing edges; but multiple pops with same d
                # could cause double counting. To avoid that, we need to process each node
                # exactly once when its distance is finalized, but counts from predecessors
                # must be fully accumulated before finalizing.
                # Standard solution: use Dijkstra with count, process node when popped,
                # and when relaxing edge (u,v,w):
                #   nd = d + w
                #   if nd < dist[v]: dist[v]=nd; cnt[v]=cnt[u]; push
                #   elif nd == dist[v]: cnt[v]=(cnt[v]+cnt[u])%MOD
                # But this can double count if u is processed multiple times with same d?
                # In Dijkstra, each node is popped at most once with its final distance
                # if we skip when d > dist[u]. But if we have multiple equal-distance paths,
                # we might pop u multiple times with same d? No, because we only push when
                # we improve dist[v] (strictly less) or equal? We push only on strict improvement.
                # So each node pushed at most once per improvement, but equal distance updates
                # don't push. So u popped once with final dist. That works.
                # But wait: if we update cnt[v] when nd == dist[v], but v might have been
                # already popped? That would be incorrect because v's outgoing edges already
                # processed. However, in Dijkstra with non-negative weights, if nd == dist[v]
                # and v already popped, then u must have dist[u] + w == dist[v] and dist[u] >= dist[v]?
                # Actually w >= 1, so dist[u] < dist[v]. So u popped before v. So when we process u,
                # v not yet popped. So safe.
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        cnt[v] = cnt[u]
                        heapq.heappush(heap, (nd, v))
                    elif nd == dist[v]:
                        cnt[v] = (cnt[v] + cnt[u]) % MOD
            cache[s] = (dist, cnt)

        dist, cnt = cache[s]
        if dist[t] == INF:
            out_lines.append("-1 0")
        else:
            out_lines.append(f"{dist[t]} {cnt[t] % MOD}")

    sys.stdout.write("\n".join(out_lines) + ("\n" if out_lines else ""))

if __name__ == "__main__":
    main()
