package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
)

const (
	mod       = 1000000007
	maxN      = 3000
	maxM      = 10000
	maxDist   = 1e18
)

type edge struct {
	to, weight int
}

type node struct {
	id       int
	distance int
}

type priorityQueue []node

func (pq priorityQueue) Len() int { return len(pq) }

func (pq priorityQueue) Less(i, j int) bool {
	return pq[i].distance < pq[j].distance
}

func (pq priorityQueue) Swap(i, j int) {
	pq[i], pq[j] = pq[j], pq[i]
}

func (pq *priorityQueue) Push(x interface{}) {
	*pq = append(*pq, x.(node))
}

func (pq *priorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	*pq = old[0 : n-1]
	return item
}

var (
	graph [maxN + 1][]edge
	dist  [maxN + 1]int
	ways  [maxN + 1]int
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 0, 1024*1024), 1024*1024)

	if !scanner.Scan() {
		fmt.Println("ERR")
		os.Exit(0)
	}
	var N, M int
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
			dist[j] = maxDist
			ways[j] = 0
		}

		dist[s] = 0
		ways[s] = 1

		pq := make(priorityQueue, 0)
		heap.Push(&pq, node{s, 0})

		for pq.Len() > 0 {
			current := heap.Pop(&pq).(node)
			u := current.id
			currentDist := current.distance

			if currentDist > dist[u] {
				continue
			}

			for _, e := range graph[u] {
				v := e.to
				newDist := dist[u] + e.weight

				if newDist < dist[v] {
					dist[v] = newDist
					ways[v] = ways[u]
					heap.Push(&pq, node{v, newDist})
				} else if newDist == dist[v] {
					ways[v] = (ways[v] + ways[u]) % mod
				}
			}
		}

		if dist[t] == maxDist {
			fmt.Println("-1 0")
		} else {
			fmt.Printf("%d %d\n", dist[t], ways[t])
		}
	}
}
