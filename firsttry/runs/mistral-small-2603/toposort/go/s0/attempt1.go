package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	tasks := make(map[string]map[string]bool)
	allTasks := make(map[string]bool)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.SplitN(line, ":", 2)
		if len(parts) != 2 {
			continue // invalid format, skip
		}

		name := strings.TrimSpace(parts[0])
		if name == "" {
			continue
		}

		deps := strings.Fields(strings.TrimSpace(parts[1]))
		depSet := make(map[string]bool)
		for _, dep := range deps {
			depSet[dep] = true
			allTasks[dep] = true
		}
		tasks[name] = depSet
		allTasks[name] = true
	}

	if len(allTasks) == 0 {
		return
	}

	// Check for cycles using Kahn's algorithm
	indegree := make(map[string]int)
	graph := make(map[string]map[string]bool)
	for task := range allTasks {
		indegree[task] = 0
		graph[task] = make(map[string]bool)
	}

	for task, deps := range tasks {
		for dep := range deps {
			if !allTasks[dep] {
				// Dependency not defined as a task - treat as external dependency
				continue
			}
			if graph[dep][task] {
				// Cycle detected (mutual dependency)
				fmt.Println("CYCLE")
				return
			}
			graph[dep][task] = true
			indegree[task]++
		}
	}

	// Initialize queue with tasks having no dependencies
	queue := []string{}
	for task, degree := range indegree {
		if degree == 0 {
			queue = append(queue, task)
		}
	}

	// Process tasks
	result := []string{}
	for len(queue) > 0 {
		// Sort lexicographically
		sort.Strings(queue)

		// Take the first task
		task := queue[0]
		queue = queue[1:]

		result = append(result, task)

		// Decrement indegree of neighbors
		for neighbor := range graph[task] {
			indegree[neighbor]--
			if indegree[neighbor] == 0 {
				queue = append(queue, neighbor)
			}
		}
	}

	// Check for cycles (if there are remaining tasks with indegree > 0)
	if len(result) != len(allTasks) {
		fmt.Println("CYCLE")
		return
	}

	// Print the result
	for _, task := range result {
		fmt.Println(task)
	}
}
