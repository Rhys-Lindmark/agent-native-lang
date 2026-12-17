package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
	"strings"
)

// PriorityQueue implements heap.Interface and holds strings.
// It is used to ensure the lexicographically smallest task is picked first.
type PriorityQueue []string

func (pq PriorityQueue) Len() int            { return len(pq) }
func (pq PriorityQueue) Less(i, j int) bool  { return pq[i] < pq[j] }
func (pq PriorityQueue) Swap(i, j int)       { pq[i], pq[j] = pq[j], pq[i] }
func (pq *PriorityQueue) Push(x interface{}) { *pq = append(*pq, x.(string)) }
func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	*pq = old[0 : n-1]
	return item
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	adj := make(map[string][]string)
	inDegree := make(map[string]int)
	allNodes := make(map[string]bool)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.SplitN(line, ":", 2)
		if len(parts) < 1 {
			continue
		}

		task := strings.TrimSpace(parts[0])
		if task == "" {
			continue
		}
		allNodes[task] = true

		if len(parts) == 2 {
			deps := strings.Fields(parts[1])
			for _, dep := range deps {
				// Avoid counting duplicate dependencies for the same task on the same line
				// but the prompt says union of dependencies across several lines.
				// To handle union correctly, we track existing edges.
				allNodes[dep] = true
				adj[dep] = append(adj[dep], task)
			}
		}
	}

	// Since a name can appear on several lines and dependencies are the union,
	// we must deduplicate the edges to calculate in-degree correctly.
	finalAdj := make(map[string][]string)
	finalInDegree := make(map[string]int)
	for node := range allNodes {
		finalInDegree[node] = 0
	}

	for u, neighbors := range adj {
		seen := make(map[string]bool)
		for _, v := range neighbors {
			if !seen[v] {
				finalAdj[u] = append(finalAdj[u], v)
				finalInDegree[v]++
				seen[v] = true
			}
		}
	}

	// Kahn's Algorithm for Topological Sort
	pq := &PriorityQueue{}
	heap.Init(pq)

	for node, degree := range finalInDegree {
		if degree == 0 {
			heap.Push(pq, node)
		}
	}

	var result []string
	for pq.Len() > 0 {
		u := heap.Pop(pq).(string)
		result = append(result, u)

		for _, v := range finalAdj[u] {
			finalInDegree[v]--
			if finalInDegree[v] == 0 {
				heap.Push(pq, v)
			}
		}
	}

	if len(result) < len(allNodes) {
		fmt.Println("CYCLE")
	} else {
		for _, node := range result {
			fmt.Println(node)
		}
	}
}
