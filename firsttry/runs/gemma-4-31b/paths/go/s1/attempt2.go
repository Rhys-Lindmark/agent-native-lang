package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
)

const MOD = 1000000007
const INF = int64(1e18)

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
	// Use a scanner for robust whitespace-separated reading
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Split(bufio.ScanWords)

	nextInt := func() int {
		scanner.Scan()
		var res int
		fmt.Sscanf(scanner.Text(), "%d", &res)
		return res
	}

	nextInt64 := func() int64 {
		scanner.Scan()
		var res int64
		fmt.Sscanf(scanner.Text(), "%d", &res)
		return res
	}

	// Read N and M
	if !scanner.Scan() {
		return
	}
	var n, m int
	fmt.Sscanf(scanner.Text(), "%d", &n)
	if !scanner.Scan() {
		return
	}
	fmt.Sscanf(scanner.Text(), "%d", &m)

	adj := make([][]Edge, n+1)
	for i := 0; i < m; i++ {
		u := nextInt()
		v := nextInt()
		w := nextInt64()
		adj[u] = append(adj[u], Edge{to: v, weight: w})
	}

	q := nextInt()

	for i := 0; i < q; i++ {
		s := nextInt()
		t := nextInt()

		// Dijkstra's algorithm
		dist := make([]int64, n+1)
		count := make([]int, n+1)
		for j := range dist {
			dist[j] = INF
		}

		dist[s] = 0
		count[s] = 1

		pq := make(PriorityQueue, 0)
		heap.Push(&pq, &Item{node: s, priority: 0})

		for pq.Len() > 0 {
			curr := heap.Pop(&pq).(*Item)
			u := curr.node
			d := curr.priority

			if d > dist[u] {
				continue
			}

			for _, edge := range adj[u] {
				v := edge.to
				newDist := d + edge.weight

				if newDist < dist[v] {
					dist[v] = newDist
					count[v] = count[u]
					heap.Push(&pq, &Item{node: v, priority: newDist})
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
