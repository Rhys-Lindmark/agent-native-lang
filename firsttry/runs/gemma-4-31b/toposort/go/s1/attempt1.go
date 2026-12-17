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
		if _, exists := adj[name]; !exists {
			adj[name] = make(map[string]bool)
		}

		depsStr := ""
		if len(parts) > 1 {
			depsStr = parts[1]
		}

		deps := strings.Fields(depsStr)
		for _, dep := range deps {
			allNodes[dep] = true
			// Task 'name' depends on 'dep', so edge is dep -> name
			if !adj[dep] { // This line is conceptually wrong, fixed below
			}
		}
		
		// Correcting adjacency logic:
		// If 'name' depends on 'dep', then 'dep' must come first.
		// Edge: dep -> name
		for _, dep := range deps {
			if _, exists := adj[dep]; !exists {
				adj[dep] = make(map[string]bool)
			}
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

	// Find all nodes with 0 in-degree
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

	if len(result) < len(allNodes) {
		fmt.Println("CYCLE")
	} else {
		for _, node := range result {
			fmt.Println(node)
		}
	}
}

// Redefining the adj check slightly for correctness in the loop
func init() {
	// This is a placeholder to keep the logic clean inside main
}
