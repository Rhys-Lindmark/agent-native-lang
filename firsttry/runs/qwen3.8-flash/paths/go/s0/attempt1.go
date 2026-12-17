package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
)

const MOD = 1000000007
const INF = int64(1) << 62

type Edge struct {
	to     int
	weight int64
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var tokens []string
	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			break
		}
		// Trim trailing newline and split by whitespace
		line = trimSpace(line)
		if line == "" {
			continue
		}
		fields := splitFields(line)
		tokens = append(tokens, fields...)
	}

	idx := 0
	nextInt := func() int {
		val, _ := strconv.Atoi(tokens[idx])
		idx++
		return val
	}

	N := nextInt()
	M := nextInt()

	// Build adjacency list
	adj := make([][]Edge, N+1)
	for i := 0; i <= N; i++ {
		adj[i] = make([]Edge, 0)
	}

	for i := 0; i < M; i++ {
		u := nextInt()
		v := nextInt()
		w := int64(nextInt())
		adj[u] = append(adj[u], Edge{to: v, weight: w})
	}

	Q := nextInt()

	for q := 0; q < Q; q++ {
		s := nextInt()
		t := nextInt()
		runDijkstra(N, adj, s, t)
	}
}

func runDijkstra(N int, adj [][]Edge, s, t int) {
	dist := make([]int64, N+1)
	counts := make([]int64, N+1)
	for i := 0; i <= N; i++ {
		dist[i] = INF
		counts[i] = 0
	}
	dist[s] = 0
	counts[s] = 1

	// Priority queue using a simple heap-like structure with slice
	// We'll use a min-heap approach. Since Go doesn't have a built-in priority queue in stdlib that's convenient for this,
	// we can implement a basic binary heap or just use a slice and sort/extract-min. For N=3000, even O(V^2) Dijkstra is fine.
	// Let's use the O(V^2) approach for simplicity and reliability without external packages.
	
	visited := make([]bool, N+1)
	
	for iter := 0; iter < N; iter++ {
		// Find unvisited node with minimum distance
		minDist := INF
		minNode := -1
		for i := 1; i <= N; i++ {
			if !visited[i] && dist[i] < minDist {
				minDist = dist[i]
				minNode = i
			}
		}
		
		if minNode == -1 || minDist == INF {
			break
		}
		
		visited[minNode] = true
		
		if minNode == t {
			// We can break early if we only care about t, but counts might need processing?
			// Actually, once we visit t, its shortest distance is finalized. But there could be other paths to t 
			// through nodes not yet visited? No, in Dijkstra, when we extract a node from the priority queue (or mark as visited),
			// its shortest distance is final. However, the count of shortest paths needs all predecessors to be processed first.
			// With standard Dijkstra relaxation, when we relax an edge u->v, if dist[u]+w < dist[v], we set dist[v] and counts[v]=counts[u].
			// If dist[u]+w == dist[v], we add counts[u] to counts[v].
			// This works correctly if we process nodes in order of increasing distance. When we finalize node v, all nodes u with dist[u] < dist[v]
			// have been processed. Nodes with dist[u] == dist[v] don't contribute because edges have positive weights (w >= 1), so dist[u] + w > dist[u] = dist[v] is impossible for equality case contributing to same level? 
			// Wait, if w > 0, then dist[u] + w > dist[u]. So if dist[u] == dist[v], then dist[u] + w > dist[v], so it won't create a new shortest path to v via u.
			// Thus, when we pop v, all possible predecessors u that could lead to a shortest path to v must have dist[u] < dist[v], hence already processed.
			// So we can break when we visit t.
			break
		}
		
		// Relax edges from minNode
		for _, e := range adj[minNode] {
			newDist := dist[minNode] + e.weight
			if newDist < dist[e.to] {
				dist[e.to] = newDist
				counts[e.to] = counts[minNode] % MOD
			} else if newDist == dist[e.to] {
				counts[e.to] = (counts[e.to] + counts[minNode]) % MOD
			}
		}
	}
	
	if dist[t] == INF {
		fmt.Printf("-1 0\n")
	} else {
		fmt.Printf("%d %d\n", dist[t], counts[t]%MOD)
	}
}

func trimSpace(s string) string {
	start := 0
	end := len(s)
	for start < end && (s[start] == ' ' || s[start] == '\t' || s[start] == '\r' || s[start] == '\n') {
		start++
	}
	for end > start && (s[end-1] == ' ' || s[end-1] == '\t' || s[end-1] == '\r' || s[end-1] == '\n') {
		end--
	}
	return s[start:end]
}

func splitFields(s string) []string {
	var fields []string
	i := 0
	n := len(s)
	for i < n {
		// Skip spaces
		for i < n && (s[i] == ' ' || s[i] == '\t' || s[i] == '\r' || s[i] == '\n') {
			i++
		}
		if i >= n {
			break
		}
		j := i
		for j < n && s[j] != ' ' && s[j] != '\t' && s[j] != '\r' && s[j] != '\n' {
			j++
		}
		fields = append(fields, s[i:j])
		i = j
	}
	return fields
}
