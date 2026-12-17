package main

import (
	"bufio"
	"container/heap"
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

// Item represents a node in the priority queue with its current shortest distance.
type Item struct {
	dist int64
	node int
}

// PriorityQueue implements heap.Interface and holds Items.
type PriorityQueue []*Item

func (pq PriorityQueue) Len() int { return len(pq) }

func (pq PriorityQueue) Less(i, j int) bool {
	return pq[i].dist < pq[j].dist
}

func (pq PriorityQueue) Swap(i, j int) {
	pq[i], pq[j] = pq[j], pq[i]
}

func (pq *PriorityQueue) Push(x interface{}) {
	item := x.(*Item)
	*pq = append(*pq, item)
}

func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	old[n-1] = nil // avoid memory leak
	*pq = old[0 : n-1]
	return item
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var N, M int
	fmt.Fscan(reader, &N, &M)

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

		// Dijkstra from s to find shortest distances
		dist := make([]int64, N+1)
		for i := 1; i <= N; i++ {
			dist[i] = INF
		}
		dist[s] = 0

		pq := &PriorityQueue{}
		heap.Init(pq)
		heap.Push(pq, &Item{dist: 0, node: s})

		for pq.Len() > 0 {
			item := heap.Pop(pq).(*Item)
			u := item.node
			d := item.dist

			if d != dist[u] {
				continue
			}

			for _, e := range adj[u] {
				v := e.to
				w := e.weight
				newDist := d + w
				if newDist < dist[v] {
					dist[v] = newDist
					heap.Push(pq, &Item{dist: newDist, node: v})
				}
			}
		}

		if dist[t] == INF {
			fmt.Fprintf(out, "-1 0\n")
			continue
		}

		// Count number of shortest paths using DP on DAG formed by shortest path edges.
		// We process nodes in increasing order of their shortest distance from s.
		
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

		ways := make([]int64, N+1)
		ways[s] = 1

		for _, nd := range nodes {
			u := nd.node
			// If ways[u] is 0, it means no shortest path reaches u yet (or u is not reachable via shortest paths from s? 
			// Actually if dist[u] < INF, there is at least one path. But due to sorting, we might process u before all predecessors are done?
			// No, predecessors have strictly smaller distance because weights >= 1. So sorting by dist ensures topological order for the DAG of shortest paths.
			if ways[u] == 0 && u != s {
				// This can happen if u is reachable but only via non-shortest paths? 
				// No, if dist[u] < INF, then there exists a shortest path. 
				// However, if we initialize ways[s]=1 and others 0, and iterate in order of increasing dist,
				// any node u with dist[u] < INF should have been updated by some predecessor v with dist[v] < dist[u].
				// Unless u==s.
				// Let's just proceed. If ways[u] is 0, adding 0 to neighbors doesn't change anything.
				continue
			}
			
			for _, e := range adj[u] {
				v := e.to
				w := e.weight
				// Check if edge u->v is part of a shortest path
				if dist[u]+w == dist[v] {
					ways[v] = (ways[v] + ways[u]) % MOD
				}
			}
		}

		fmt.Fprintf(out, "%d %d\n", dist[t], ways[t])
	}
}
