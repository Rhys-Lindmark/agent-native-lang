package main

import (
	"bufio"
	"fmt"
	"os"
)

const MOD = 1000000007
const INF = int64(1) << 60

func main() {
	in := bufio.NewReaderSize(os.Stdin, 1<<16)
	out := bufio.NewWriterSize(os.Stdout, 1<<16)
	defer out.Flush()

	readInt := func() int {
		var c byte
		var x int
		var neg bool
		for {
			b, err := in.ReadByte()
			if err != nil {
				return 0
			}
			c = b
			if c == '-' {
				neg = true
				continue
			}
			if c >= '0' && c <= '9' {
				x = int(c - '0')
				break
			}
		}
		for {
			b, err := in.ReadByte()
			if err != nil {
				break
			}
			c = b
			if c < '0' || c > '9' {
				break
			}
			x = x*10 + int(c-'0')
		}
		if neg {
			return -x
		}
		return x
	}

	N := readInt()
	M := readInt()

	type edge struct {
		to int
		w  int64
	}
	adj := make([][]edge, N+1)
	for i := 0; i < M; i++ {
		u := readInt()
		v := readInt()
		w := readInt()
		if u < 1 || u > N || v < 1 || v > N {
			fmt.Fprintln(out, "ERR")
			return
		}
		adj[u] = append(adj[u], edge{v, int64(w)})
	}

	Q := readInt()
	queries := make([][2]int, Q)
	for i := 0; i < Q; i++ {
		s := readInt()
		t := readInt()
		queries[i][0] = s
		queries[i][1] = t
	}

	// Dijkstra from each distinct source (Q <= 10).
	type srcInfo struct {
		dist []int64
		cnt  []int64
	}
	cache := make(map[int]*srcInfo)

	for qi := 0; qi < Q; qi++ {
		s := queries[qi][0]
		t := queries[qi][1]
		if s < 1 || s > N || t < 1 || t > N {
			fmt.Fprintln(out, "ERR")
			return
		}

		info := cache[s]
		if info == nil {
			dist := make([]int64, N+1)
			cnt := make([]int64, N+1)
			visited := make([]bool, N+1)
			for i := 1; i <= N; i++ {
				dist[i] = INF
			}
			dist[s] = 0
			cnt[s] = 1

			// Simple O(N^2) Dijkstra; N <= 3000.
			for iter := 0; iter < N; iter++ {
				u := -1
				best := INF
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
						cnt[e.to] = cnt[u]
					} else if nd == dist[e.to] {
						cnt[e.to] = (cnt[e.to] + cnt[u]) % MOD
					}
				}
			}

			info = &srcInfo{dist: dist, cnt: cnt}
			cache[s] = info
		}

		if info.dist[t] >= INF {
			fmt.Fprintln(out, "-1 0")
		} else {
			fmt.Fprintf(out, "%d %d\n", info.dist[t], info.cnt[t]%MOD)
		}
	}
}
