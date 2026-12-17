package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Task struct {
	name     string
	priority int64
	seq      int64 // sequence number for tie-breaking (lower is earlier eligible)
}

// MaxHeap implementation for tasks
type MaxHeap struct {
	tasks []Task
	size  int
}

func NewMaxHeap() *MaxHeap {
	return &MaxHeap{
		tasks: make([]Task, 0),
		size:  0,
	}
}

func (h *MaxHeap) Len() int {
	return h.size
}

func (h *MaxHeap) Less(i, j int) bool {
	// We want max heap by priority, then min seq for ties
	if h.tasks[i].priority != h.tasks[j].priority {
		return h.tasks[i].priority > h.tasks[j].priority
	}
	return h.tasks[i].seq < h.tasks[j].seq
}

func (h *MaxHeap) Swap(i, j int) {
	h.tasks[i], h.tasks[j] = h.tasks[j], h.tasks[i]
}

func (h *MaxHeap) Push(x interface{}) {
	h.tasks = append(h.tasks, x.(Task))
	h.size++
}

func (h *MaxHeap) Pop() interface{} {
	old := h.tasks
	n := len(old)
	x := old[n-1]
	old[n-1] = Task{} // avoid memory leak
	h.tasks = old[0 : n-1]
	h.size--
	return x
}

func (h *MaxHeap) Peek() (Task, bool) {
	if h.size == 0 {
		return Task{}, false
	}
	return h.tasks[0], true
}

func (h *MaxHeap) Fix(index int) {
	// Sift down from index
	for {
		largest := index
		left := 2*index + 1
		right := 2*index + 2

		if left < h.size && h.Less(left, largest) {
			largest = left
		}
		if right < h.size && h.Less(right, largest) {
			largest = right
		}
		if largest != index {
			h.Swap(index, largest)
			index = largest
		} else {
			break
		}
	}
}

func (h *MaxHeap) SiftUp(index int) {
	for index > 0 {
		parent := (index - 1) / 2
		if h.Less(index, parent) {
			h.Swap(index, parent)
			index = parent
		} else {
			break
		}
	}
}

func (h *MaxHeap) Remove(taskName string) bool {
	// Find the task and remove it, then fix the heap
	idx := -1
	for i := 0; i < h.size; i++ {
		if h.tasks[i].name == taskName {
			idx = i
			break
		}
	}
	if idx == -1 {
		return false
	}
	// Replace with last element
	last := h.size - 1
	h.tasks[idx] = h.tasks[last]
	h.Pop()
	if idx < h.size {
		h.Fix(idx)
		h.SiftUp(idx)
	}
	return true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	heap := NewMaxHeap()
	taskMap := make(map[string]bool) // name -> exists in waiting queue? 
	// Actually we just need to check existence. The heap stores the data.
	// But if a task is RUN, it's removed from heap and map.
	
	var globalSeq int64 = 0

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
			if len(parts) != 3 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			name := parts[1]
			pStr := parts[2]
			p, err := strconv.ParseInt(pStr, 10, 64)
			if err != nil {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			if taskMap[name] {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			globalSeq++
			t := Task{name: name, priority: p, seq: globalSeq}
			heap.Push(t)
			taskMap[name] = true
			fmt.Fprintln(writer, "OK")

		case "RUN":
			if heap.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
				continue
			}
			top, ok := heap.Peek()
			if !ok {
				fmt.Fprintln(writer, "IDLE")
				continue
			}
			heap.Pop()
			delete(taskMap, top.name)
			fmt.Fprintln(writer, top.name)

		case "PEEK":
			if heap.Len() == 0 {
				fmt.Fprintln(writer, "IDLE")
				continue
			}
			top, ok := heap.Peek()
			if !ok {
				fmt.Fprintln(writer, "IDLE")
				continue
			}
			fmt.Fprintln(writer, top.name)

		case "BOOST":
			if len(parts) != 3 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			name := parts[1]
			dStr := parts[2]
			d, err := strconv.ParseInt(dStr, 10, 64)
			if err != nil {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			if !taskMap[name] {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			// Find in heap
			found := false
			for i := 0; i < heap.Len(); i++ {
				if heap.tasks[i].name == name {
					heap.tasks[i].priority += d
					globalSeq++
					heap.tasks[i].seq = globalSeq // becomes eligible now, after all existing
					found = true
					// Re-heapify this position
					heap.Fix(i)
					heap.SiftUp(i)
					break
				}
			}
			if found {
				fmt.Fprintln(writer, "OK")
			} else {
				fmt.Fprintln(writer, "ERR")
			}

		case "COUNT":
			fmt.Fprintln(writer, heap.Len())

		default:
			// Unknown command
			fmt.Fprintln(writer, "ERR")
		}
	}
}
