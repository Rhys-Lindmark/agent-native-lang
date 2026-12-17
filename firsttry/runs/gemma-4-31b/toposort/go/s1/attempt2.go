package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
	"strings"
)

// PriorityQueue implements heap.Interface and holds strings.
// We use this to ensure the lexicographically smallest task is picked next.
type PriorityQueue []string

func (pq PriorityQueue) Len() int           { return len(pq) }
func (pq PriorityQueue) Less(i, j int) bool { return pq[i] < pq[j] }
func (pq PriorityQueue) Swap(i, j int)      { pq[i], pq[j] = pq[j], pq[i] }

func (pq *PriorityQueue) Push(x interface{}) {
	*pq = append(*pq, x.(string))
}

func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	*pq = old[0 : n-1]
	return item
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	adj := make(map[string]map[string]bool)
	inDegree := make(map[string]int)
	allNodes := make(map[string]bool)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.SplitN(line, ":", 2)
		name := strings.TrimSpace(parts[0])
		if name == "" {
			continue
		}

		allNodes[name] = true

		depsStr := ""
		if len(parts) > 1 {
			depsStr = parts[1]
		}

		deps := strings.Fields(depsStr)
		for _, dep := range deps {
			allNodes[dep] = true
			if adj[dep] == nil {
				adj[dep] = make(map[string]bool)
			}
			// Check if the edge dep -> name already exists to avoid over-counting inDegree
			if !adj[dep][name] {
				adj[dep][name] = true
				inDegree[name]++
			}
		}
	}

	if len(allNodes) == 0 {
		return
	}

	pq := &PriorityQueue{}
	heap.Init(pq)

	// Initialize queue with all nodes that have no dependencies (in-degree 0)
	for node := range allNodes {
		if inDegree[node] == 0 {
			heap.Push(pq, node)
		}
	}

	var result []string
	for pq.Len() > 0 {
		u := heap.Pop(pq).(string)
		result = append(result, u)

		for v := range adj[u] {
			inDegree[v]--
			if inDegree[v] == 0 {
				heap.Push(pq, v)
			}
		}
	}

	// If the number of sorted nodes is less than the total nodes, a cycle exists
	if len(result) < len(allNodes) {
		fmt.Println("CYCLE")
	} else {
		for _, node := range result {
			fmt.Println(node)
		}
	}
}
