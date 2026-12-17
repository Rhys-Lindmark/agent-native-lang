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
	nodes := make(map[string]bool)

	addNode := func(n string) {
		if !nodes[n] {
			nodes[n] = true
			deps[n] = make(map[string]bool)
		}
	}

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		idx := strings.Index(line, ":")
		if idx < 0 {
			continue
		}
		name := strings.TrimSpace(line[:idx])
		if name == "" {
			continue
		}
		addNode(name)
		rest := line[idx+1:]
		for _, d := range strings.Fields(rest) {
			addNode(d)
			deps[name][d] = true
		}
	}

	// Build reverse graph: for each task n depending on d, edge d -> n.
	// indeg[n] = number of dependencies of n.
	indeg := make(map[string]int, len(nodes))
	for n := range nodes {
		indeg[n] = len(deps[n])
	}
	dependents := make(map[string][]string, len(nodes))
	for n := range nodes {
		for d := range deps[n] {
			dependents[d] = append(dependents[d], n)
		}
	}

	var ready []string
	for n := range nodes {
		if indeg[n] == 0 {
			ready = append(ready, n)
		}
	}
	sort.Strings(ready)

	var result []string
	for len(ready) > 0 {
		n := ready[0]
		ready = ready[1:]
		result = append(result, n)
		for _, dep := range dependents[n] {
			indeg[dep]--
			if indeg[dep] == 0 {
				pos := sort.SearchStrings(ready, dep)
				ready = append(ready, "")
				copy(ready[pos+1:], ready[pos:])
				ready[pos] = dep
			}
		}
	}

	if len(result) != len(nodes) {
		fmt.Println("CYCLE")
		return
	}

	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for _, n := range result {
		fmt.Fprintln(out, n)
	}
}
