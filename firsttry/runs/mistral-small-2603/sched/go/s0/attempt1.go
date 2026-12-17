package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	var tasks []task
	nameToIndex := make(map[string]int)

	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		parts := strings.Split(line, " ")
		cmd := parts[0]

		switch cmd {
		case "ADD":
			name := parts[1]
			p, _ := strconv.ParseInt(parts[2], 10, 64)
			if _, exists := nameToIndex[name]; exists {
				fmt.Println("ERR")
			} else {
				tasks = append(tasks, task{name: name, priority: p, index: len(tasks)})
				nameToIndex[name] = len(tasks) - 1
				fmt.Println("OK")
			}
		case "RUN":
			if len(tasks) == 0 {
				fmt.Println("IDLE")
			} else {
				best := 0
				for i := 1; i < len(tasks); i++ {
					if tasks[i].priority > tasks[best].priority ||
					   (tasks[i].priority == tasks[best].priority && tasks[i].index < tasks[best].index) {
						best = i
					}
				}
				fmt.Println(tasks[best].name)
				// Remove by swapping with last and popping
				last := len(tasks) - 1
				if best != last {
					tasks[best], tasks[last] = tasks[last], tasks[best]
					nameToIndex[tasks[best].name] = best
				}
				delete(nameToIndex, tasks[last].name)
				tasks = tasks[:last]
			}
		case "PEEK":
			if len(tasks) == 0 {
				fmt.Println("IDLE")
			} else {
				best := 0
				for i := 1; i < len(tasks); i++ {
					if tasks[i].priority > tasks[best].priority ||
					   (tasks[i].priority == tasks[best].priority && tasks[i].index < tasks[best].index) {
						best = i
					}
				}
				fmt.Println(tasks[best].name)
			}
		case "BOOST":
			name := parts[1]
			d, _ := strconv.ParseInt(parts[2], 10, 64)
			if idx, exists := nameToIndex[name]; exists {
				tasks[idx].priority += d
				tasks[idx].index = len(tasks) // Mark as newly eligible
				fmt.Println("OK")
			} else {
				fmt.Println("ERR")
			}
		case "COUNT":
			fmt.Println(len(tasks))
		}
	}
}

type task struct {
	name     string
	priority int64
	index    int // order of eligibility
}
