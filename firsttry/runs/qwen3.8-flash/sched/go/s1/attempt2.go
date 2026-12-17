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
	eligible uint64 // sequence number when task became eligible
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	// Map from name to index in the heap for O(1) lookup and updates
	taskMap := make(map[string]int)
	// The heap of tasks, stored as a slice. We use a max-heap based on priority,
	// then min-heap based on eligible time (earlier wins).
	var heap []Task
	seqCounter := uint64(0)

	// Helper functions for heap operations
	less := func(i, j int) bool {
		if heap[i].priority != heap[j].priority {
			return heap[i].priority > heap[j].priority // higher priority first
		}
		return heap[i].eligible < heap[j].eligible // earlier eligible first
	}

	siftDown := func(start int) {
		size := len(heap)
		for {
			left := 2*start + 1
			right := 2*start + 2
			smallest := start

			if left < size && less(left, smallest) {
				smallest = left
			}
			if right < size && less(right, smallest) {
				smallest = right
			}
			if smallest != start {
				heap[start], heap[smallest] = heap[smallest], heap[start]
				taskMap[heap[start].name] = start
				taskMap[heap[smallest].name] = smallest
				start = smallest
			} else {
				break
			}
		}
	}

	push := func(t Task) {
		heap = append(heap, t)
		idx := len(heap) - 1
		taskMap[t.name] = idx
		for idx > 0 {
			parent := (idx - 1) / 2
			if less(idx, parent) {
				heap[idx], heap[parent] = heap[parent], heap[idx]
				taskMap[heap[idx].name] = idx
				taskMap[heap[parent].name] = parent
				idx = parent
			} else {
				break
			}
		}
	}

	pop := func() Task {
		if len(heap) == 0 {
			return Task{}
		}
		root := heap[0]
		lastIdx := len(heap) - 1
		heap[0] = heap[lastIdx]
		heap = heap[:lastIdx]
		delete(taskMap, root.name)
		if len(heap) > 0 {
			taskMap[heap[0].name] = 0
			siftDown(0)
		}
		return root
	}

	updateTask := func(name string, newPriority int64, newEligible uint64) {
		idx, ok := taskMap[name]
		if !ok {
			return
		}
		oldPriority := heap[idx].priority
		oldEligible := heap[idx].eligible
		
		heap[idx].priority = newPriority
		heap[idx].eligible = newEligible

		// Determine if we need to sift up or down
		// If the task became "smaller" (more urgent) according to our less function, sift up.
		// If it became "larger" (less urgent), sift down.
		
		// Check against parent
		if idx > 0 {
			parent := (idx - 1) / 2
			if less(idx, parent) {
				// Sift up
				for idx > 0 {
					parent := (idx - 1) / 2
					if less(idx, parent) {
						heap[idx], heap[parent] = heap[parent], heap[idx]
						taskMap[heap[idx].name] = idx
						taskMap[heap[parent].name] = parent
						idx = parent
					} else {
						break
					}
				}
				return
			}
		}
		
		// Check against children by just sifting down from current position
		// Note: If it didn't move up, it might need to move down if priority decreased significantly
		// or eligible time increased significantly making it less urgent than children.
		siftDown(idx)
	}

	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			break
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}

		tokens := strings.Split(line, " ")
		cmd := tokens[0]

		switch cmd {
		case "ADD":
			name := tokens[1]
			pStr := tokens[2]
			p, _ := strconv.ParseInt(pStr, 10, 64)
			if _, exists := taskMap[name]; exists {
				fmt.Fprintln(writer, "ERR")
			} else {
				seqCounter++
				t := Task{name: name, priority: p, eligible: seqCounter}
				push(t)
				fmt.Fprintln(writer, "OK")
			}

		case "RUN":
			if len(heap) == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				t := pop()
				fmt.Fprintln(writer, t.name)
			}

		case "PEEK":
			if len(heap) == 0 {
				fmt.Fprintln(writer, "IDLE")
			} else {
				fmt.Fprintln(writer, heap[0].name)
			}

		case "BOOST":
			name := tokens[1]
			dStr := tokens[2]
			d, _ := strconv.ParseInt(dStr, 10, 64)
			if _, exists := taskMap[name]; !exists {
				fmt.Fprintln(writer, "ERR")
			} else {
				idx := taskMap[name]
				newPriority := heap[idx].priority + d
				seqCounter++
				newEligible := seqCounter
				updateTask(name, newPriority, newEligible)
				fmt.Fprintln(writer, "OK")
			}

		case "COUNT":
			fmt.Fprintln(writer, len(heap))

		default:
			// Unknown command, skip or handle error? Problem says well-formed commands.
		}
	}
}
