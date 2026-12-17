package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// Node represents an element in the doubly linked list
type Node struct {
	key   string
	value string
	prev  *Node
	next  *Node
}

// LRUCache implements the LRU logic
type LRUCache struct {
	capacity int
	cache    map[string]*Node
	head     *Node // Dummy head
	tail     *Node // Dummy tail
}

func NewLRUCache(capacity int) *LRUCache {
	l := &LRUCache{
		capacity: capacity,
		cache:    make(map[string]*Node),
		head:     &Node{},
		tail:     &Node{},
	}
	l.head.next = l.tail
	l.tail.prev = l.head
	return l
}

func (l *LRUCache) remove(node *Node) {
	node.prev.next = node.next
	node.next.prev = node.prev
}

func (l *LRUCache) addToFront(node *Node) {
	node.next = l.head.next
	node.prev = l.head
	l.head.next.prev = node
	l.head.next = node
}

func (l *LRUCache) moveToFront(node *Node) {
	l.remove(node)
	l.addToFront(node)
}

func (l *LRUCache) Get(key string) string {
	if l.capacity == 0 {
		return "-1"
	}
	if node, ok := l.cache[key]; ok {
		l.moveToFront(node)
		return node.value
	}
	return "-1"
}

func (l *LRUCache) Put(key, value string) {
	if l.capacity == 0 {
		return
	}
	if node, ok := l.cache[key]; ok {
		node.value = value
		l.moveToFront(node)
	} else {
		if len(l.cache) >= l.capacity {
			// Evict LRU (node before dummy tail)
			lru := l.tail.prev
			delete(l.cache, lru.key)
			l.remove(lru)
		}
		newNode := &Node{key: key, value: value}
		l.cache[key] = newNode
		l.addToFront(newNode)
	}
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	
	// Read capacity
	if !scanner.Scan() {
		return
	}
	capStr := strings.TrimSpace(scanner.Text())
	capacity, err := strconv.Atoi(capStr)
	if err != nil {
		// If capacity is invalid, we cannot proceed normally
		return
	}

	lru := NewLRUCache(capacity)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		parts := strings.Fields(line)
		if len(parts) == 0 {
			continue
		}

		cmd := parts[0]
		switch cmd {
		case "GET":
			if len(parts) >= 2 {
				val := lru.Get(parts[1])
				fmt.Fprintln(writer, val)
			}
		case "PUT":
			if len(parts) >= 3 {
				lru.Put(parts[1], parts[2])
			}
		}
	}
}
