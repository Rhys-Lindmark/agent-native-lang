package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Map from task name to its set of dependencies (union across all lines)
	depsMap := make(map[string]map[string]bool)
	// Set of all tasks that appear anywhere (as a defined task or as a dependency)
	allTasks := make(map[string]bool)

	for {
		line, err := reader.ReadString('\n')
		if err != nil && line == "" {
			break
		}
		// Remove trailing newline and carriage return if present
		line = strings.TrimRight(line, "\r\n")

		// Ignore blank lines
		if strings.TrimSpace(line) == "" {
			continue
		}

		// Parse "name: dep1 dep2 ..."
		colonIdx := strings.Index(line, ":")
		if colonIdx < 0 {
			// No colon found; treat entire line as a task with no deps? 
			// The spec says lines are of the form "name: dep1 dep2 ...", so we assume colon exists.
			// But to be safe, skip malformed lines or handle gracefully.
			continue
		}

		name := strings.TrimSpace(line[:colonIdx])
		if name == "" {
			continue
		}

		depPart := strings.TrimSpace(line[colonIdx+1:])
		var depNames []string
		if depPart != "" {
			depNames = strings.Fields(depPart)
		}

		// Initialize the entry for this task if not already present
		if _, ok := depsMap[name]; !ok {
			depsMap[name] = make(map[string]bool)
		}
		allTasks[name] = true

		for _, dep := range depNames {
			dep = strings.TrimSpace(dep)
			if dep == "" {
				continue
			}
			depsMap[name][dep] = true
			allTasks[dep] = true
		}
	}

	// Collect all task names and sort them lexicographically by byte value
	tasks := make([]string, 0, len(allTasks))
	for t := range allTasks {
		tasks = append(tasks, t)
	}
	sort.Strings(tasks) // Go's sort.Strings sorts by byte value for ASCII-like strings

	n := len(tasks)
	if n == 0 {
		return
	}

	// Build adjacency list and in-degree count for topological sort (Kahn's algorithm)
	// We need to map task names to indices for efficient processing
	taskToIdx := make(map[string]int, n)
	for i, t := range tasks {
		taskToIdx[t] = i
	}

	inDegree := make([]int, n)
	adjList := make([][]int, n) // adjList[i] contains indices of tasks that depend on i

	for i, t := range tasks {
		if depSet, ok := depsMap[t]; ok {
			for dep := range depSet {
				j, ok := taskToIdx[dep]
				if !ok {
					// This shouldn't happen since allTasks includes deps
					continue
				}
				// t depends on dep, so dep -> t edge in dependency graph
				// For Kahn's, we track in-degree of t based on how many deps it has
				inDegree[i]++
				adjList[j] = append(adjList[j], i)
			}
		}
	}

	// Use a priority queue (min-heap by task name) to always pick the lexicographically smallest ready task
	// Since we sorted tasks lexicographically, we can use index order as tie-breaker but we need to compare by name.
	// Let's implement a simple heap using container/heap interface or just maintain a sorted slice.
	// Given constraints aren't specified, let's use a proper min-heap approach via container/heap.

	// Actually, let's just use a simple approach: collect ready nodes into a slice, keep it sorted.
	// Or better: use a heap.

	type HeapItem struct {
		idx int
	}
	// We'll implement a min-heap based on the task name at that index
	// Since tasks are sorted lexicographically, lower index means smaller name.
	// Wait - is that true? Yes, because we sorted `tasks` with sort.Strings which is lexicographic by bytes.
	// So comparing indices directly gives the correct ordering.

	readyHeap := make([]int, 0)
	pushReady := func(idx int) {
		readyHeap = append(readyHeap, idx)
		// Bubble up
		i := len(readyHeap) - 1
		for i > 0 {
			parent := (i - 1) / 2
			if readyHeap[parent] <= readyHeap[i] {
				break
			}
			readyHeap[parent], readyHeap[i] = readyHeap[i], readyHeap[parent]
			i = parent
		}
	}
	popReady := func() int {
		if len(readyHeap) == 0 {
			return -1
		}
		top := readyHeap[0]
		last := len(readyHeap) - 1
		readyHeap[0] = readyHeap[last]
		readyHeap = readyHeap[:last]
		// Bubble down
		i := 0
		for {
			left := 2*i + 1
			right := 2*i + 2
			smallest := i
			if left < len(readyHeap) && readyHeap[left] < readyHeap[smallest] {
				smallest = left
			}
			if right < len(readyHeap) && readyHeap[right] < readyHeap[smallest] {
				smallest = right
			}
			if smallest == i {
				break
			}
			readyHeap[i], readyHeap[smallest] = readyHeap[smallest], readyHeap[i]
			i = smallest
		}
		return top
	}

	// Initialize: push all tasks with in-degree 0
	for i := 0; i < n; i++ {
		if inDegree[i] == 0 {
			pushReady(i)
		}
	}

	result := make([]string, 0, n)
	count := 0

	for len(readyHeap) > 0 {
		idx := popReady()
		result = append(result, tasks[idx])
		count++

		// Decrease in-degree for all neighbors (tasks that depend on this one)
		for _, next := range adjList[idx] {
			inDegree[next]--
			if inDegree[next] == 0 {
				pushReady(next)
			}
		}
	}

	if count != n {
		fmt.Println("CYCLE")
	} else {
		for _, t := range result {
			fmt.Println(t)
		}
	}
}
