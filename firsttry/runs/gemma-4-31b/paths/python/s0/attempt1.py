import heapq
import sys

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    ptr = 0
    N = int(input_data[ptr])
    M = int(input_data[ptr + 1])
    ptr += 2
    
    # Adjacency list: adj[u] = [(v, w), ...]
    adj = [[] for _ in range(N + 1)]
    for _ in range(M):
        u = int(input_data[ptr])
        v = int(input_data[ptr + 1])
        w = int(input_data[ptr + 2])
        adj[u].append((v, w))
        ptr += 3
    
    Q = int(input_data[ptr])
    ptr += 1
    
    MOD = 1000000007
    
    # Process each query
    for _ in range(Q):
        s = int(input_data[ptr])
        t = int(input_data[ptr + 1])
        ptr += 2
        
        if s == t:
            print("0 1")
            continue
        
        # Dijkstra's algorithm
        # dist[i] stores the shortest distance from s to i
        # count[i] stores the number of shortest paths from s to i
        dist = [float('inf')] * (N + 1)
        count = [0] * (N + 1)
        
        dist[s] = 0
        count[s] = 1
        
        # Priority queue stores (distance, node)
        pq = [(0, s)]
        
        while pq:
            d, u = heapq.heappop(pq)
            
            if d > dist[u]:
                continue
            
            # Optimization: if we reached t and d is the shortest, 
            # we can't find a shorter path to t, but we might find 
            # other paths of the same length. However, standard Dijkstra 
            # handles this. To optimize, we could stop if d > dist[t].
            if d > dist[t]:
                break
                
            for v, w in adj[u]:
                new_dist = d + w
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    count[v] = count[u]
                    heapq.heappush(pq, (new_dist, v))
                elif new_dist == dist[v]:
                    count[v] = (count[v] + count[u]) % MOD
        
        if dist[t] == float('inf'):
            print("-1 0")
        else:
            print(f"{dist[t]} {count[t]}")

if __name__ == "__main__":
    solve()
