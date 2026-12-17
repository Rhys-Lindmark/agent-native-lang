package main

import (
	"bufio"
	"fmt"
	"os"
)

const (
	mod       = 1000000007
	maxN      = 3000
	maxM      = 10000
	maxDist   = 1e18
	invalid   = -1
	unvisited = -2
)

type edge struct {
	to, weight int
}

var (
	graph  [maxN + 1][]edge
	dist   [maxN + 1]int
	ways   [maxN + 1]int
	N, M   int
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 0, 1024*1024), 1024*1024)

	if !scanner.Scan() {
		fmt.Println("ERR")
		os.Exit(0)
	}
	_, err := fmt.Sscanf(scanner.Text(), "%d %d", &N, &M)
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	for i := 1; i <= N; i++ {
		graph[i] = graph[i][:0]
	}

	for i := 0; i < M; i++ {
		if !scanner.Scan() {
			fmt.Println("ERR")
			os.Exit(0)
		}
		var u, v, w int
		_, err := fmt.Sscanf(scanner.Text(), "%d %d %d", &u, &v, &w)
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		graph[u] = append(graph[u], edge{v, w})
	}

	if !scanner.Scan() {
		fmt.Println("ERR")
		os.Exit(0)
	}
	var Q int
	_, err = fmt.Sscanf(scanner.Text(), "%d", &Q)
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	for i := 0; i < Q; i++ {
		if !scanner.Scan() {
			fmt.Println("ERR")
			os.Exit(0)
		}
		var s, t int
		_, err := fmt.Sscanf(scanner.Text(), "%d %d", &s, &t)
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}

		for j := 1; j <= N; j++ {
			dist[j] = unvisited
			ways[j] = invalid
		}

		dist[s] = 0
		if s == t {
			ways[s] = 1
		} else {
			ways[s] = 0
		}

		updated := true
		for updated {
			updated = false
			for u := 1; u <= N; u++ {
				if dist[u] == unvisited {
					continue
				}
				if dist[u] == invalid {
					continue
				}
				for _, e := range graph[u] {
					v := e.to
					newDist := dist[u] + e.weight
					if dist[v] == unvisited || newDist < dist[v] {
						dist[v] = newDist
						ways[v] = ways[u]
						updated = true
					} else if newDist == dist[v] {
						ways[v] = (ways[v] + ways[u]) % mod
						updated = true
					}
				}
			}
		}

		if dist[t] == unvisited {
			fmt.Println("-1 0")
		} else {
			fmt.Printf("%d %d\n", dist[t], ways[t])
		}
	}
}
