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

func (h *MaxHeap) Remove(task Task) bool {
	// Find the task and remove it, then fix the heap
	idx := -1
	for i := 0; i < h.size; i++ {
		if h.tasks[i].name == task.name && h.tasks[i].priority == task.priority && h.tasks[i].seq == task.seq {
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
	taskMap := make(map[string]*Task) // name -> pointer to task in heap? But we store by value. Let's use a different approach.
	// Actually, since BOOST changes priority, we need to update the heap. 
	// With a slice-based heap, updating an arbitrary element requires finding it and re-heapifying.
	// Given at most 20000 commands, O(n) per operation is acceptable.
	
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
			if _, exists := taskMap[name]; exists {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			globalSeq++
			t := Task{name: name, priority: p, seq: globalSeq}
			heap.Push(t)
			taskMap[name] = &t
			// Since we pushed by value, the pointer in map might be stale if we don't handle carefully.
			// Let's rethink: storing pointers in a slice-based heap is tricky with standard library container/heap if we modify values.
			// For simplicity with small N, let's just search linearly when needed.
			// But ADD needs to check existence. Map handles that.
			// The issue is BOOST needs to find the task in the heap to update its priority and re-heapify.
			// If we store the task in the map as a pointer, and the heap stores copies, they diverge.
			// Better: Heap stores indices or we just rebuild/search.
			// Given constraints, let's keep heap as slice of Tasks, and map name->index is not stable because heap swaps.
			// So for BOOST, we search the heap slice for the name.
			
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
			if _, exists := taskMap[name]; !exists {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			// Find in heap
			found := false
			for i := 0; i < heap.Len(); i++ {
				if heap.tasks[i].name == name {
					heap.tasks[i].priority += d
					heap.tasks[i].seq = globalSeq + 1 // becomes eligible now, after all existing
					globalSeq++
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
			// Unknown command, ignore or error? Spec doesn't say. Assume well-formed so shouldn't happen.
			fmt.Fprintln(writer, "ERR")
		}
	}
}
