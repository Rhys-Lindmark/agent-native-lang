package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type node struct {
	key  string
	val  string
	prev *node
	next *node
}

type lru struct {
	cap   int
	m     map[string]*node
	head  *node
	tail  *node
}

func newLRU(c int) *lru {
	head := &node{}
	tail := &node{}
	head.next = tail
	tail.prev = head
	return &lru{
		cap:  c,
		m:    make(map[string]*node),
		head: head,
		tail: tail,
	}
}

func (l *lru) remove(n *node) {
	n.prev.next = n.next
	n.next.prev = n.prev
}

func (l *lru) addFront(n *node) {
	n.next = l.head.next
	n.prev = l.head
	l.head.next.prev = n
	l.head.next = n
}

func (l *lru) get(k string) (string, bool) {
	if l.cap == 0 {
		return "", false
	}
	n, ok := l.m[k]
	if !ok {
		return "", false
	}
	l.remove(n)
	l.addFront(n)
	return n.val, true
}

func (l *lru) put(k, v string) {
	if l.cap == 0 {
		return
	}
	if n, ok := l.m[k]; ok {
		n.val = v
		l.remove(n)
		l.addFront(n)
		return
	}
	n := &node{key: k, val: v}
	l.m[k] = n
	l.addFront(n)
	if len(l.m) > l.cap {
		evict := l.tail.prev
		l.remove(evict)
		delete(l.m, evict.key)
	}
}

func main() {
	reader := bufio.NewReaderSize(os.Stdin, 1<<20)
	writer := bufio.NewWriterSize(os.Stdout, 1<<20)
	defer writer.Flush()

	line, err := reader.ReadString('\n')
	if err != nil && line == "" {
		return
	}
	line = strings.TrimSpace(line)
	capVal, err := strconv.Atoi(line)
	if err != nil {
		fmt.Fprintln(writer, "ERR")
		return
	}
	if capVal < 0 || capVal > 100000 {
		fmt.Fprintln(writer, "ERR")
		return
	}

	cache := newLRU(capVal)

	for {
		line, err = reader.ReadString('\n')
		if len(line) == 0 && err != nil {
			break
		}
		s := strings.TrimSpace(line)
		if s == "" {
			if err != nil {
				break
			}
			continue
		}
		parts := strings.Fields(s)
		if len(parts) == 0 {
			if err != nil {
				break
			}
			continue
		}
		switch parts[0] {
		case "GET":
			if len(parts) != 2 {
				fmt.Fprintln(writer, "ERR")
			} else {
				if v, ok := cache.get(parts[1]); ok {
					fmt.Fprintln(writer, v)
				} else {
					fmt.Fprintln(writer, "-1")
				}
			}
		case "PUT":
			if len(parts) != 3 {
				fmt.Fprintln(writer, "ERR")
			} else {
				cache.put(parts[1], parts[2])
			}
		default:
			fmt.Fprintln(writer, "ERR")
		}
		if err != nil {
			break
		}
	}
}
