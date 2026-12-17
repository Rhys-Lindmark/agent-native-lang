package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Task struct {
	name     string
	priority int64
	seq      int64
	index    int
}

type PriorityQueue []*Task

func (pq PriorityQueue) Len() int { return len(pq) }

func (pq PriorityQueue) Less(i, j int) bool {
	if pq[i].priority != pq[j].priority {
		return pq[i].priority > pq[j].priority
	}
	return pq[i].seq < pq[j].seq
}

func (pq PriorityQueue) Swap(i, j int) {
	pq[i], pq[j] = pq[j], pq[i]
	pq[i].index = i
	pq[j].index = j
}

func (pq *PriorityQueue) Push(x interface{}) {
	n := len(*pq)
	task := x.(*Task)
	task.index = n
	*pq = append(*pq, task)
}

func (pq *PriorityQueue) Pop() interface{} {
	old := *pq
	n := len(old)
	task := old[n-1]
	old[n-1] = nil
	task.index = -1
	*pq = old[0 : n-1]
	return task
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 0, 64*1024), 1024*1024)

	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	pq := &PriorityQueue{}
	heap.Init(pq)

	tasks := make(map[string]*Task)
	var seqCounter int64 = 0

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
			if _, exists := tasks[name]; exists {
				fmt.Fprintln(writer, "ERR")
			} else {
				task := &Task{name: name, priority: p, seq: seqCounter}
				seqCounter++
				tasks[name] = task
				heap.Push(pq, task)
				fmt.Fprintln(writer, "OK")
			}
		case "RUN":
			if pq.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				task := heap.Pop(pq).(*Task)
				delete(tasks, task.name)
				fmt.Fprintln(writer, task.name)
			}
		case "PEEK":
			if pq.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				fmt.Fprintln(writer, (*pq)[0].name)
			}
		case "BOOST":
			name := parts[1]
			d, _ := strconv.ParseInt(parts[2], 10, 64)
			if task, exists := tasks[name]; exists {
				task.priority += d
				task.seq = seqCounter
				seqCounter++
				heap.Fix(pq, task.index)
				fmt.Fprintln(writer, "OK")
			} else {
				fmt.Fprintln(writer, "ERR")
			}
		case "COUNT":
			fmt.Fprintln(writer, pq.Len())
		}
	}
}
