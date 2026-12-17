package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// Task represents a process in the priority queue.
type Task struct {
	name     string
	priority int64
	index    int64 // Used to track arrival order for tie-breaking
	heapIdx  int    // Index in the heap slice
}

// PriorityQueue implements heap.Interface and holds Tasks.
type PriorityQueue []*Task

func (pq PriorityQueue) Len() int { return len(pq) }

func (pq PriorityQueue) Less(i, j int) bool {
	// Higher priority wins.
	if pq[i].priority != pq[j].priority {
		return pq[i].priority > pq[j].priority
	}
	// If priorities are equal, the one that entered (or was boosted) earliest wins.
	return pq[i].index < pq[j].index
}

func (pq PriorityQueue) Swap(i, j int) {
	pq[i], pq[j] = pq[j], pq[i]
	pq[i].heapIdx = i
	pq[j].heapIdx = j
}

func (pq *PriorityQueue) Push(x interface{}) {
	n := len(*pq)
	item := x.(*Task)
	item.heapIdx = n
	*pq = append(*pq, item)
}

func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	item.heapIdx = -1
	*pq = old[0 : n-1]
	return item
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	pq := make(PriorityQueue, 0)
	heap.Init(&pq)
	
	// Map to keep track of waiting tasks by name for O(1) lookup and BOOST
	taskMap := make(map[string]*Task)
	
	// Global counter to track "eligibility time"
	var globalTimer int64 = 0

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Fields(line)
		if len(parts) == 0 {
			continue
		}

		cmd := parts[0]

		switch cmd {
		case "ADD":
			if len(parts) < 3 {
				continue
			}
			name := parts[1]
			p, _ := strconv.ParseInt(parts[2], 10, 64)
			if _, exists := taskMap[name]; exists {
				fmt.Fprintln(writer, "ERR")
			} else {
				task := &Task{
					name:     name,
					priority: p,
					index:    globalTimer,
				}
				globalTimer++
				taskMap[name] = task
				heap.Push(&pq, task)
				fmt.Fprintln(writer, "OK")
			}

		case "RUN":
			if pq.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				task := heap.Pop(&pq).(*Task)
				delete(taskMap, task.name)
				fmt.Fprintln(writer, task.name)
			}

		case "PEEK":
			if pq.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				fmt.Fprintln(writer, pq[0].name)
			}

		case "BOOST":
			if len(parts) < 3 {
				continue
			}
			name := parts[1]
			d, _ := strconv.ParseInt(parts[2], 10, 64)
			if task, exists := taskMap[name]; exists {
				task.priority += d
				task.index = globalTimer
				globalTimer++
				heap.Fix(&pq, task.heapIdx)
				fmt.Fprintln(writer, "OK")
			} else {
				fmt.Fprintln(writer, "ERR")
			}

		case "COUNT":
			fmt.Fprintln(writer, len(taskMap))
		}
	}
}
