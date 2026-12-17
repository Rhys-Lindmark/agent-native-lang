package main

import (
	"bufio"
	"fmt"
	"os"
)

const MOD = 1000000007
const INF = int64(1) << 62

type Edge struct {
	to int
	w  int64
}

func main() {
	reader := bufio.NewReaderSize(os.Stdin, 1<<20)
	writer := bufio.NewWriterSize(os.Stdout, 1<<20)
	defer writer.Flush()

	var N, M int
	if _, err := fmt.Fscan(reader, &N, &M); err != nil {
		fmt.Fprintln(writer, "ERR")
		return
	}

	adj := make([][]Edge, N+1)
	for i := 0; i < M; i++ {
		var u, v int
		var w int64
		if _, err := fmt.Fscan(reader, &u, &v, &w); err != nil {
			fmt.Fprintln(writer, "ERR")
			return
		}
		adj[u] = append(adj[u], Edge{v, w})
	}

	var Q int
	if _, err := fmt.Fscan(reader, &Q); err != nil {
		fmt.Fprintln(writer, "ERR")
		return
	}

	type Query struct{ s, t int }
	queries := make([]Query, Q)
	for i := 0; i < Q; i++ {
		var s, t int
		if _, err := fmt.Fscan(reader, &s, &t); err != nil {
			fmt.Fprintln(writer, "ERR")
			return
		}
		queries[i] = Query{s, t}
	}

	// Dijkstra from each distinct source
	// N up to 3000, M up to 10000, Q up to 10.
	// Using simple O(N^2) Dijkstra per source is fine: 3000^2 = 9e6 per source, *10 = 9e7.
	// Actually we can use binary heap for speed.

	// We'll run Dijkstra per distinct source, caching results.
	type Result struct {
		dist  []int64
		count []int64
	}
	cache := make(map[int]*Result)

	dijkstra := func(src int) *Result {
		dist := make([]int64, N+1)
		count := make([]int64, N+1)
		visited := make([]bool, N+1)
		for i := 1; i <= N; i++ {
			dist[i] = INF
		}
		dist[src] = 0
		count[src] = 1

		// Simple O(N^2) Dijkstra
		for iter := 0; iter < N; iter++ {
			// find unvisited node with min dist
			u := -1
			var best int64 = INF
			for i := 1; i <= N; i++ {
				if !visited[i] && dist[i] < best {
					best = dist[i]
					u = i
				}
			}
			if u == -1 {
				break
			}
			visited[u] = true
			for _, e := range adj[u] {
				nd := dist[u] + e.w
				if nd < dist[e.to] {
					dist[e.to] = nd
					count[e.to] = count[u]
				} else if nd == dist[e.to] {
					count[e.to] = (count[e.to] + count[u]) % MOD
				}
			}
		}
		return &Result{dist, count}
	}

	for _, q := range queries {
		res, ok := cache[q.s]
		if !ok {
			res = dijkstra(q.s)
			cache[q.s] = res
		}
		if res.dist[q.t] >= INF {
			fmt.Fprintln(writer, "-1 0")
		} else {
			fmt.Fprintf(writer, "%d %d\n", res.dist[q.t], res.count[q.t]%MOD)
		}
	}
}
