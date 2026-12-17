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

	// Ensure every task has an entry
	for t := range allTasks {
		if deps[t] == nil {
			deps[t] = make(map[string]bool)
		}
	}

	// Kahn's algorithm with lexicographic tie-breaking
	indeg := make(map[string]int)
	for t := range allTasks {
		indeg[t] = 0
	}
	for _, ds := range deps {
		for d := range ds {
			indeg[d]++
		}
	}

	// Build reverse edges: dep -> tasks that depend on it
	rdeps := make(map[string][]string)
	for t, ds := range deps {
		for d := range ds {
			rdeps[d] = append(rdeps[d], t)
		}
	}

	// Ready set as sorted slice
	var ready []string
	for t := range allTasks {
		if indeg[t] == 0 {
			ready = append(ready, t)
		}
	}
	sort.Strings(ready)

	var result []string
	for len(ready) > 0 {
		// Pop smallest
		t := ready[0]
		ready = ready[1:]
		result = append(result, t)
		for _, r := range rdeps[t] {
			indeg[r]--
			if indeg[r] == 0 {
				// Insert r into ready maintaining sorted order
				idx := sort.SearchStrings(ready, r)
				ready = append(ready, "")
				copy(ready[idx+1:], ready[idx:])
				ready[idx] = r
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
