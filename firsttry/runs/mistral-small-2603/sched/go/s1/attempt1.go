package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Task struct {
	name      string
	priority  int64
	createdAt int64
}

type PriorityQueue struct {
	tasks []*Task
}

func (pq *PriorityQueue) Push(task *Task) {
	pq.tasks = append(pq.tasks, task)
}

func (pq *PriorityQueue) Pop() *Task {
	if len(pq.tasks) == 0 {
		return nil
	}
	highest := pq.tasks[0]
	for i := 1; i < len(pq.tasks); i++ {
		if pq.tasks[i].priority > highest.priority ||
			(pq.tasks[i].priority == highest.priority && pq.tasks[i].createdAt < highest.createdAt) {
			highest = pq.tasks[i]
		}
	}
	var newTasks []*Task
	for _, t := range pq.tasks {
		if t != highest {
			newTasks = append(newTasks, t)
		}
	}
	pq.tasks = newTasks
	return highest
}

func (pq *PriorityQueue) Peek() *Task {
	if len(pq.tasks) == 0 {
		return nil
	}
	highest := pq.tasks[0]
	for i := 1; i < len(pq.tasks); i++ {
		if pq.tasks[i].priority > highest.priority ||
			(pq.tasks[i].priority == highest.priority && pq.tasks[i].createdAt < highest.createdAt) {
			highest = pq.tasks[i]
		}
	}
	return highest
}

func (pq *PriorityQueue) Contains(name string) *Task {
	for _, t := range pq.tasks {
		if t.name == name {
			return t
		}
	}
	return nil
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	queue := &PriorityQueue{}
	var counter int64 = 0

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		parts := strings.Split(line, " ")
		cmd := parts[0]

		switch cmd {
		case "ADD":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			name := parts[1]
			priority, err := strconv.ParseInt(parts[2], 10, 64)
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			if queue.Contains(name) != nil {
				fmt.Println("ERR")
			} else {
				task := &Task{name: name, priority: priority, createdAt: counter}
				queue.Push(task)
				counter++
				fmt.Println("OK")
			}

		case "RUN":
			task := queue.Pop()
			if task == nil {
				fmt.Println("IDLE")
			} else {
				fmt.Println(task.name)
			}

		case "PEEK":
			task := queue.Peek()
			if task == nil {
				fmt.Println("IDLE")
			} else {
				fmt.Println(task.name)
			}

		case "BOOST":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			name := parts[1]
			delta, err := strconv.ParseInt(parts[2], 10, 64)
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			task := queue.Contains(name)
			if task == nil {
				fmt.Println("ERR")
			} else {
				task.priority += delta
				task.createdAt = counter
				counter++
				fmt.Println("OK")
			}

		case "COUNT":
			fmt.Println(len(queue.tasks))

		default:
			fmt.Println("ERR")
		}
	}
}
