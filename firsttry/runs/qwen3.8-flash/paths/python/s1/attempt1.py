import sys
import heapq

MOD = 1000000007

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    
    N = int(data[idx]); idx += 1
    M = int(data[idx]); idx += 1
    
    # Build adjacency list
    adj = [[] for _ in range(N + 1)]
    for _ in range(M):
        u = int(data[idx]); idx += 1
        v = int(data[idx]); idx += 1
        w = int(data[idx]); idx += 1
        adj[u].append((v, w))
    
    Q = int(data[idx]); idx += 1
    queries = []
    for _ in range(Q):
        s = int(data[idx]); idx += 1
        t = int(data[idx]); idx += 1
        queries.append((s, t))
    
    results = []
    for s, t in queries:
        if s == t:
            results.append("0 1")
            continue
        
        # Dijkstra from s
        INF = float('inf')
        dist = [INF] * (N + 1)
        count = [0] * (N + 1)
        
        dist[s] = 0
        count[s] = 1
        
        # Priority queue: (distance, node)
        pq = [(0, s)]
        
        while pq:
            d, u = heapq.heappop(pq)
            
            if d > dist[u]:
                continue
            
            # If we've already found a shorter path to u, skip
            # Note: with parallel edges and same distance, we still need to process
            # But standard dijkstra handles this by checking d > dist[u]
            
            for v, w in adj[u]:
                new_dist = d + w
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    count[v] = count[u]
                    heapq.heappush(pq, (new_dist, v))
                elif new_dist == dist[v]:
                    count[v] = (count[v] + count[u]) % MOD
        
        if dist[t] == INF:
            results.append("-1 0")
        else:
            results.append(f"{dist[t]} {count[t]}")
    
    sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    main()
