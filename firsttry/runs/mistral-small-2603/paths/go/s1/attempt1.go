package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
)

func main() {
	in := bufio.NewReader(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	var N, M int
	fmt.Fscan(in, &N, &M)

	edges := make([][3]int, 0, M)
	for i := 0; i < M; i++ {
		var u, v, w int
		fmt.Fscan(in, &u, &v, &w)
		edges = append(edges, [3]int{u, v, w})
	}

	var Q int
	fmt.Fscan(in, &Q)

	const mod = 1000000007

	for q := 0; q < Q; q++ {
		var s, t int
		fmt.Fscan(in, &s, &t)

		if s == t {
			fmt.Fprintln(out, "0 1")
			continue
		}

		dist := make([]int, N+1)
		count := make([]int, N+1)
		for i := 1; i <= N; i++ {
			dist[i] = -1
		}

		dist[s] = 0
		count[s] = 1

		for i := 0; i < N-1; i++ {
			changed := false
			for _, e := range edges {
				u, v, w := e[0], e[1], e[2]
				if dist[u] == -1 {
					continue
				}
				if dist[v] == -1 || dist[v] > dist[u]+w {
					dist[v] = dist[u] + w
					count[v] = count[u]
					changed = true
				} else if dist[v] == dist[u]+w {
					count[v] = (count[v] + count[u]) % mod
					changed = true
				}
			}
			if !changed {
				break
			}
		}

		if dist[t] == -1 {
			fmt.Fprintln(out, "-1 0")
		} else {
			fmt.Fprintln(out, dist[t], count[t])
		}
	}
}
