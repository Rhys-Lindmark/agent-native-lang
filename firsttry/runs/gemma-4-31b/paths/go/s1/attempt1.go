package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
)

const MOD = 1000000007

type Edge struct {
	to     int
	weight int64
}

type Item struct {
	node     int
	priority int64
	index    int
}

type PriorityQueue []*Item

func (pq PriorityQueue) Len() int           { return len(pq) }
func (pq PriorityQueue) Less(i, j int) bool { return pq[i].priority < pq[j].priority }
func (pq PriorityQueue) Swap(i, j int) {
	pq[i], pq[j] = pq[j], pq[i]
	pq[i].index = i
	pq[j].index = j
}

func (pq *PriorityQueue) Push(x interface{}) {
	n := len(*pq)
	item := x.(*Item)
	item.index = n
	*pq = append(*pq, item)
}

func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	old[n-1] = nil
	item.index = -1
	*pq = old[0 : n-1]
	return item
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var n, m int
	if _, err := fmt.Fscanf(reader, "%d %d", &n, &m); err != nil {
		return
	}

	adj := make([][]Edge, n+1)
	for i := 0; i < m; i++ {
		var u, v int
		var w int64
		fmt.Fscanf(reader, "%d %d %d", &u, &v, &w)
		adj[u] = append(adj[u], Edge{to: v, weight: w})
	}

	var q int
	fmt.Fscanf(reader, "%d", &q)

	for i := 0; i < q; i++ {
		var s, t int
		fmt.Fscanf(reader, "%d %d", &s, &t)

		if s == t {
			fmt.Println("0 1")
			continue
		}

		dist := make([]int64, n+1)
		count := make([]int, n+1)
		for j := range dist {
			dist[j] = -1
		}

		dist[s] = 0
		count[s] = 1

		pq := make(PriorityQueue, 0)
		heap.Push(&pq, &Item{node: s, priority: 0})

		for pq.Len() > 0 {
			curr := heap.Pop(&pq).(*Item)
			u := curr.node
			d := curr.priority

			if d > dist[u] && dist[u] != -1 {
				continue
			}

			for _, edge := range adj[u] {
				v := edge.to
				newDist := d + edge.weight

				if dist[v] == -1 || newDist < dist[v] {
					dist[v] = newDist
					count[v] = count[u]
					heap.Push(&pq, &Item{node: v, priority: newDist})
				} else if newDist == dist[v] {
					count[v] = (count[v] + count[u]) % MOD
				}
			}
		}

		if dist[t] == -1 {
			fmt.Println("-1 0")
		} else {
			fmt.Printf("%d %d\n", dist[t], count[t])
		}
	}
}

