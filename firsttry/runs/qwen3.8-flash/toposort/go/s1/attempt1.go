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
	var lines []string
	for {
		line, err := reader.ReadString('\n')
		if err != nil && line == "" {
			break
		}
		line = strings.TrimRight(line, "\r\n")
		lines = append(lines, line)
		if err != nil {
			break
		}
	}

	// Map to store dependencies for each task
	depsMap := make(map[string]map[string]bool)
	allTasks := make(map[string]bool)

	for _, line := range lines {
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		colonIdx := strings.Index(line, ":")
		if colonIdx < 0 {
			// No colon? Treat entire line as a task with no deps? 
			// Problem says "lines of the form name: dep1 dep2 ..."
			// If malformed, we might ignore or treat as task. Let's assume valid input per spec.
			// But to be safe, if no colon, skip or treat as task name only?
			// Spec says "ignore blank lines". Doesn't say what to do with invalid lines.
			// We'll skip lines without colon.
			continue
		}
		name := strings.TrimSpace(line[:colonIdx])
		if name == "" {
			continue
		}
		depStr := strings.TrimSpace(line[colonIdx+1:])
		
		if _, ok := depsMap[name]; !ok {
			depsMap[name] = make(map[string]bool)
		}
		allTasks[name] = true

		if depStr != "" {
			fields := strings.Fields(depStr)
			for _, dep := range fields {
				if dep == "" {
					continue
				}
				depsMap[name][dep] = true
				allTasks[dep] = true
				if _, ok := depsMap[dep]; !ok {
					depsMap[dep] = make(map[string]bool)
				}
			}
		}
	}

	// Check for cycles and perform topological sort with lexicographical order
	// Kahn's algorithm

	// Calculate in-degrees
	inDegree := make(map[string]int)
	for t := range allTasks {
		inDegree[t] = 0
	}
	
	// Build reverse adjacency: for each task u, its dependencies v mean edge v -> u
	// So u depends on v => v must come before u.
	// In-degree of u is number of dependencies it has that are not yet processed.
	// Wait, standard Kahn's:
	// Graph edges: dependency -> dependent. If A depends on B, then B -> A.
	// In-degree of A increases by 1 for each dependency B.
	
	adjacency := make(map[string][]string) // From dependency to dependents
	
	for u := range allTasks {
		if depsMap[u] == nil {
			continue
		}
		for v := range depsMap[u] {
			// v is a dependency of u, so edge v -> u
			adjacency[v] = append(adjacency[v], u)
			inDegree[u]++
		}
	}

	// Initialize queue with tasks having in-degree 0
	var ready []string
	for t := range allTasks {
		if inDegree[t] == 0 {
			ready = append(ready, t)
		}
	}
	sort.Strings(ready)

	var result []string
	count := 0

	for len(ready) > 0 {
		// Pick lexicographically smallest
		t := ready[0]
		ready = ready[1:]
		
		result = append(result, t)
		count++
		
		// Process neighbors
		for _, neighbor := range adjacency[t] {
			inDegree[neighbor]--
			if inDegree[neighbor] == 0 {
				ready = append(ready, neighbor)
			}
		}
		// Re-sort ready list to maintain lexicographical order
		sort.Strings(ready)
	}

	if count != len(allTasks) {
		fmt.Println("CYCLE")
	} else {
		for _, t := range result {
			fmt.Println(t)
		}
	}
}
