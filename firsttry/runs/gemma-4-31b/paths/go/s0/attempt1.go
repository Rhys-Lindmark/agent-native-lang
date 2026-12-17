package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
)

const MOD = 1000000007
const INF = 1e18

type Edge struct {
	to     int
	weight int64
}

type Item struct {
	node int
	dist int64
}

type PriorityQueue []*Item

func (pq PriorityQueue) Len() int           { return len(pq) }
func (pq PriorityQueue) Less(i, j int) bool { return pq[i].dist < pq[j].dist }
func (pq PriorityQueue) Swap(i, j int)      { pq[i], pq[j] = pq[j], pq[i] }
func (pq *PriorityQueue) Push(x interface{}) {
	*pq = append(*pq, x.(*Item))
}
func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	*pq = old[0 : n-1]
	return item
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var N, M int
	if _, err := fmt.Fscan(reader, &N, &M); err != nil {
		return
	}

	adj := make([][]Edge, N+1)
	for i := 0; i < M; i++ {
		var u, v int
		var w int64
		fmt.Fscan(reader, &u, &v, &w)
		adj[u] = append(adj[u], Edge{v, w})
	}

	var Q int
	fmt.Fscan(reader, &Q)

	for q := 0; q < Q; q++ {
		var s, t int
		fmt.Fscan(reader, &s, &t)

		dist := make([]int64, N+1)
		count := make([]int, N+1)
		for i := range dist {
			dist[i] = INF
		}

		dist[s] = 0
		count[s] = 1

		pq := &PriorityQueue{}
		heap.Push(pq, &Item{node: s, dist: 0})

		for pq.Len() > 0 {
			curr := heap.Pop(pq).(*Item)
			u := curr.node
			d := curr.dist

			if d > dist[u] {
				continue
			}

			for _, edge := range adj[u] {
				v := edge.to
				newDist := d + edge.weight
				if newDist < dist[v] {
					dist[v] = newDist
					count[v] = count[u]
					heap.Push(pq, &Item{node: v, dist: newDist})
				} else if newDist == dist[v] {
					count[v] = (count[v] + count[u]) % MOD
				}
			}
		}

		if dist[t] == INF {
			fmt.Println("-1 0")
		} else {
			fmt.Printf("%d %d\n", dist[t], count[t])
		}
	}
}
