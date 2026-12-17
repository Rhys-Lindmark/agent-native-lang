import heapq
import sys

def solve():
    # Read all input at once and split by whitespace
    try:
        input_data = sys.stdin.read().split()
    except EOFError:
        return
    
    if not input_data:
        return

    ptr = 0
    N = int(input_data[ptr])
    M = int(input_data[ptr+1])
    ptr += 2
    
    # Adjacency list: adj[u] = [(v, w), ...]
    adj = [[] for _ in range(N + 1)]
    for _ in range(M):
        u = int(input_data[ptr])
        v = int(input_data[ptr+1])
        w = int(input_data[ptr+2])
        adj[u].append((v, w))
        ptr += 3
        
    Q = int(input_data[ptr])
    ptr += 1
    
    MOD = 1000000007
    
    # Process each query
    for _ in range(Q):
        s = int(input_data[ptr])
        t = int(input_data[ptr+1])
        ptr += 2
        
        # Dijkstra's algorithm to find shortest path and count
        # dist[i] = minimum distance from s to i
        # count[i] = number of shortest paths from s to i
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
            
            # If we reached the target, we can't stop early because 
            # we need the count, but since weights are positive, 
            # Dijkstra's guarantees we find the shortest distance.
            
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

