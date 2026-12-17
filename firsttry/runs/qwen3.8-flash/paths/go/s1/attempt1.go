package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
)

const MOD = 1000000007
const INF int64 = 1 << 62

type Edge struct {
	to     int
	weight int64
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var N, M int
	fmt.Fscan(reader, &N, &M)

	// Build adjacency list for forward graph (for Dijkstra from source)
	// We need to handle parallel edges correctly: each edge is distinct.
	// For path counting, we need to know all incoming edges when processing a node in topological order of distances.
	
	// Store all edges for building reverse graph or just use forward graph with careful DP.
	// Standard approach: Run Dijkstra to get dist[]. Then build DAG of shortest paths.
	// In the DAG, an edge u->v is included if dist[u] + w == dist[v].
	// Count paths using topological sort on this DAG.
	
	// Since N <= 3000, M <= 10000, Q <= 10, we can run Dijkstra per query.
	// Complexity: O(Q * (M log N)) which is fine.
	
	adj := make([][]Edge, N+1)
	for i := 0; i < M; i++ {
		var u, v int
		var w int64
		fmt.Fscan(reader, &u, &v, &w)
		adj[u] = append(adj[u], Edge{to: v, weight: w})
	}

	var Q int
	fmt.Fscan(reader, &Q)

	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	for q := 0; q < Q; q++ {
		var s, t int
		fmt.Fscan(reader, &s, &t)

		if s == t {
			fmt.Fprintf(out, "0 1\n")
			continue
		}

		// Dijkstra from s
		dist := make([]int64, N+1)
		for i := 1; i <= N; i++ {
			dist[i] = INF
		}
		dist[s] = 0

		// Min-heap implementation using slice and container/heap would be standard, 
		// but let's use a simple priority queue via slice + heap interface or just use a sorted set approach?
		// Go stdlib has container/heap. Let's use it.
		
		pq := &PriorityQueue{}
		*pq = append(*pq, Item{dist: 0, node: s})
		
		visited := make([]bool, N+1)
		
		for pq.Len() > 0 {
			item := (*pq)[0]
			heapPop(pq)
			
			if visited[item.node] {
				continue
			}
			visited[item.node] = true
			
			if item.dist != dist[item.node] {
				continue
			}
			
			for _, e := range adj[item.node] {
				newDist := dist[item.node] + e.weight
				if newDist < dist[e.to] {
					dist[e.to] = newDist
					heapPush(pq, Item{dist: newDist, node: e.to})
				}
			}
		}

		if dist[t] == INF {
			fmt.Fprintf(out, "-1 0\n")
			continue
		}

		// Now count number of shortest paths from s to t modulo MOD.
		// We can do this by processing nodes in increasing order of distance.
		// First, collect all nodes that are reachable and have finite distance.
		// Sort them by distance.
		
		type NodeDist struct {
			node int
			d    int64
		}
		nodes := make([]NodeDist, 0, N)
		for i := 1; i <= N; i++ {
			if dist[i] < INF {
				nodes = append(nodes, NodeDist{i, dist[i]})
			}
		}
		sort.Slice(nodes, func(i, j int) bool {
			return nodes[i].d < nodes[j].d
		})

		// ways[i] = number of shortest paths from s to i
		ways := make([]int64, N+1)
		ways[s] = 1

		for _, nd := range nodes {
			u := nd.node
			if ways[u] == 0 && u != s {
				continue // Not part of any shortest path tree from s yet, or unreachable in terms of counting
			}
			for _, e := range adj[u] {
				v := e.to
				w := e.weight
				// Check if this edge is part of a shortest path
				if dist[u] + w == dist[v] {
					ways[v] = (ways[v] + ways[u]) % MOD
				}
			}
		}

		fmt.Fprintf(out, "%d %d\n", dist[t], ways[t])
	}
}

// PriorityQueue implements heap.Interface
type Item struct {
	dist int64
	node int
}

type PriorityQueue []Item

func (pq PriorityQueue) Len() int           { return len(pq) }
func (pq PriorityQueue) Less(i, j int) bool   { return pq[i].dist < pq[j].dist }
func (pq PriorityQueue) Swap(i, j int)         { pq[i], pq[j] = pq[j], pq[i] }
func (pq *PriorityQueue) Push(x interface{}) {
	*pq = append(*pq, x.(Item))
}
func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	*pq = old[0 : n-1]
	return item
}

// Helper functions to avoid importing container/heap explicitly if we want minimal deps, 
// but container/heap is standard library. Let's use it properly.

import "container/heap"

func heapPush(pq *PriorityQueue, item Item) {
	heap.Push(pq, item)
}

func heapPop(pq *PriorityQueue) Item {
	return heap.Pop(pq).(Item)
}

