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
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)

	deps := make(map[string]map[string]bool)
	allTasks := make(map[string]bool)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		colon := strings.Index(line, ":")
		if colon < 0 {
			continue
		}
		name := strings.TrimSpace(line[:colon])
		if name == "" {
			continue
		}
		rest := line[colon+1:]
		allTasks[name] = true
		if deps[name] == nil {
			deps[name] = make(map[string]bool)
		}
		for _, dep := range strings.Fields(rest) {
			allTasks[dep] = true
			deps[name][dep] = true
		}
	}

	for t := range allTasks {
		if deps[t] == nil {
			deps[t] = make(map[string]bool)
		}
	}

	// indegree[task] = number of dependencies not yet resolved
	indeg := make(map[string]int)
	for t := range allTasks {
		indeg[t] = len(deps[t])
	}

	// dependents[d] = tasks that depend on d
	dependents := make(map[string][]string)
	for t, ds := range deps {
		for d := range ds {
			dependents[d] = append(dependents[d], t)
		}
	}

	var ready []string
	for t := range allTasks {
		if indeg[t] == 0 {
			ready = append(ready, t)
		}
	}
	sort.Strings(ready)

	var result []string
	for len(ready) > 0 {
		t := ready[0]
		ready = ready[1:]
		result = append(result, t)
		for _, u := range dependents[t] {
			indeg[u]--
			if indeg[u] == 0 {
				idx := sort.SearchStrings(ready, u)
				ready = append(ready, "")
				copy(ready[idx+1:], ready[idx:])
				ready[idx] = u
			}
		}
	}

	if len(result) != len(allTasks) {
		fmt.Println("CYCLE")
		return
	}

	var out strings.Builder
	for _, t := range result {
		out.WriteString(t)
		out.WriteByte('\n')
	}
	os.Stdout.WriteString(out.String())
}
