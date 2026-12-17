import sys
import heapq

def solve():
    data = sys.stdin.read().split()
    if not data:
        return
    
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
    
    MOD = 1000000007
    
    results = []
    
    for _ in range(Q):
        s = int(data[idx]); idx += 1
        t = int(data[idx]); idx += 1
        
        # Dijkstra's algorithm with path counting
        dist = [float('inf')] * (N + 1)
        count = [0] * (N + 1)
        
        dist[s] = 0
        count[s] = 1
        
        heap = [(0, s)]
        
        while heap:
            d, u = heapq.heappop(heap)
            
            if d > dist[u]:
                continue
            
            # If we've already found a better path to u, skip processing further? 
            # Actually, in standard Dijkstra with counts, we need to be careful.
            # When we pop a node, its shortest distance is finalized.
            # But multiple entries might exist for same node with same or different distances.
            
            for v, w in adj[u]:
                new_dist = d + w
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    count[v] = count[u] % MOD
                    heapq.heappush(heap, (new_dist, v))
                elif new_dist == dist[v]:
                    count[v] = (count[v] + count[u]) % MOD
        
        if dist[t] == float('inf'):
            results.append("-1 0")
        else:
            results.append(f"{dist[t]} {count[t]}")
    
    print("\n".join(results))

if __name__ == "__main__":
    solve()
