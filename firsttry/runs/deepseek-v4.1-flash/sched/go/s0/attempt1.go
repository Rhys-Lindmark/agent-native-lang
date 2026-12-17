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

type TaskHeap []*Task

func (h TaskHeap) Len() int { return len(h) }
func (h TaskHeap) Less(i, j int) bool {
	if h[i].priority != h[j].priority {
		return h[i].priority > h[j].priority
	}
	return h[i].seq < h[j].seq
}
func (h TaskHeap) Swap(i, j int) {
	h[i], h[j] = h[j], h[i]
	h[i].index = i
	h[j].index = j
}
func (h *TaskHeap) Push(x interface{}) {
	t := x.(*Task)
	t.index = len(*h)
	*h = append(*h, t)
}
func (h *TaskHeap) Pop() interface{} {
	old := *h
	n := len(old)
	t := old[n-1]
	old[n-1] = nil
	t.index = -1
	*h = old[:n-1]
	return t
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	tasksByName := make(map[string]*Task)
	h := &TaskHeap{}
	heap.Init(h)
	var seqCounter int64 = 0

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		parts := strings.Split(line, " ")
		cmd := parts[0]

		switch cmd {
		case "ADD":
			name := parts[1]
			p, _ := strconv.ParseInt(parts[2], 10, 64)
			if _, exists := tasksByName[name]; exists {
				fmt.Fprintln(writer, "ERR")
			} else {
				t := &Task{name: name, priority: p, seq: seqCounter}
				seqCounter++
				heap.Push(h, t)
				tasksByName[name] = t
				fmt.Fprintln(writer, "OK")
			}
		case "RUN":
			if h.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				t := heap.Pop(h).(*Task)
				delete(tasksByName, t.name)
				fmt.Fprintln(writer, t.name)
			}
		case "PEEK":
			if h.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				fmt.Fprintln(writer, (*h)[0].name)
			}
		case "BOOST":
			name := parts[1]
			d, _ := strconv.ParseInt(parts[2], 10, 64)
			t, exists := tasksByName[name]
			if !exists {
				fmt.Fprintln(writer, "ERR")
			} else {
				t.priority += d
				t.seq = seqCounter
				seqCounter++
				heap.Fix(h, t.index)
				fmt.Fprintln(writer, "OK")
			}
		case "COUNT":
			fmt.Fprintln(writer, h.Len())
		}
	}
}
