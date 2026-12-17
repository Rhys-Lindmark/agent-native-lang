package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

type Task struct {
	Name         string
	Dependencies map[string]bool
}

func main() {
	// Read all input lines
	var tasks []Task
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Split(line, ":")
		if len(parts) != 2 {
			continue
		}

		name := strings.TrimSpace(parts[0])
		deps := strings.Fields(strings.TrimSpace(parts[1]))

		// Create or update task
		found := false
		for i := range tasks {
			if tasks[i].Name == name {
				for _, dep := range deps {
					tasks[i].Dependencies[dep] = true
				}
				found = true
				break
			}
		}

		if !found {
			dependencies := make(map[string]bool)
			for _, dep := range deps {
				dependencies[dep] = true
			}
			tasks = append(tasks, Task{
				Name:         name,
				Dependencies: dependencies,
			})
		}
	}

	if err := scanner.Err(); err != nil {
		fmt.Fprintln(os.Stderr, "error reading input:", err)
		os.Exit(1)
	}

	// Collect all task and dependency names
	allTasks := make(map[string]bool)
	for _, task := range tasks {
		allTasks[task.Name] = true
		for dep := range task.Dependencies {
			allTasks[dep] = true
		}
	}

	// Create a map of all tasks for easy lookup
	taskMap := make(map[string]*Task)
	for i := range tasks {
		taskMap[tasks[i].Name] = &tasks[i]
	}

	// Check for cycles
	visited := make(map[string]bool)
	onStack := make(map[string]bool)
	hasCycle := false

	var cycleCheck func(string)
	cycleCheck = func(name string) {
		if visited[name] {
			return
		}
		visited[name] = true
		onStack[name] = true

		if taskMap[name] != nil {
			for dep := range taskMap[name].Dependencies {
				if !allTasks[dep] {
					continue
				}
				if onStack[dep] {
					hasCycle = true
					return
				}
				cycleCheck(dep)
				if hasCycle {
					return
				}
			}
		}

		onStack[name] = false
	}

	for name := range allTasks {
		if !visited[name] {
			cycleCheck(name)
			if hasCycle {
				break
			}
		}
	}

	if hasCycle {
		fmt.Println("CYCLE")
		return
	}

	// Topological sort
	result := []string{}
	inDegree := make(map[string]int)
	adj := make(map[string][]string)

	// Initialize in-degree and adjacency list
	for name := range allTasks {
		inDegree[name] = 0
		adj[name] = []string{}
	}

	// Build graph
	for name := range allTasks {
		if taskMap[name] != nil {
			for dep := range taskMap[name].Dependencies {
				if allTasks[dep] {
					adj[dep] = append(adj[dep], name)
					inDegree[name]++
				}
			}
		}
	}

	// Find all tasks with in-degree 0
	queue := []string{}
	for name := range allTasks {
		if inDegree[name] == 0 {
			queue = append(queue, name)
		}
	}

	// Process tasks
	for len(queue) > 0 {
		// Sort lexicographically
		sort.Strings(queue)

		// Take the first task
		name := queue[0]
		queue = queue[1:]
		result = append(result, name)

		// Decrease in-degree of neighbors
		for _, neighbor := range adj[name] {
			inDegree[neighbor]--
			if inDegree[neighbor] == 0 {
				queue = append(queue, neighbor)
			}
		}
	}

	// Print results
	for _, name := range result {
		fmt.Println(name)
	}
}
