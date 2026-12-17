package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// Task represents a schedulable item.
type Task struct {
	name     string
	priority int64
	index    int // The index of the item in the heap.
	seq      int // Sequence number to handle tie-breaking (FIFO for same priority)
}

// PriorityQueue implements heap.Interface and holds Tasks.
type PriorityQueue []*Task

func (pq PriorityQueue) Len() int { return len(pq) }

func (pq PriorityQueue) Less(i, j int) bool {
	// Highest priority wins. 
	// If priorities are equal, the one with the larger sequence number 
	// (the one that became eligible latest) would normally lose, 
	// but the prompt says: "among equal priorities the one that became eligible earliest wins".
	// However, BOOST makes a task "eligible now", meaning it moves to the back of the tie-break queue.
	// Therefore, for the same priority, the one with the LOWER sequence number wins.
	if pq[i].priority == pq[j].priority {
		return pq[i].seq < pq[j].seq
	}
	return pq[i].priority > pq[j].priority
}

func (pq PriorityQueue) Swap(i, j int) {
	pq[i], pq[j] = pq[j], pq[i]
	pq[i].index = i
	pq[j].index = j
}

func (pq *PriorityQueue) Push(x interface{}) {
	n := len(*pq)
	item := x.(*Task)
	item.index = n
	*pq = append(*pq, item)
}

func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	item := old[n-1]
	item.index = -1
	*pq = old[0 : n-1]
	return item
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	pq := make(PriorityQueue, 0)
	heap.Init(&pq)
	
	// Map to track tasks currently in the queue for O(1) lookup by name
	taskMap := make(map[string]*Task)
	// Global sequence counter to track eligibility order
	seqCounter := 0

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
					seq:      seqCounter,
				}
				seqCounter++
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
				task.seq = seqCounter // Update eligibility to "now" (latest)
				seqCounter++
				heap.Fix(&pq, task.index)
				fmt.Fprintln(writer, "OK")
			} else {
				fmt.Fprintln(writer, "ERR")
			}

		case "COUNT":
			fmt.Fprintln(writer, len(pq))
		}
	}
}
