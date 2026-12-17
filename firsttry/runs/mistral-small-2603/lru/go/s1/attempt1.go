package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Node struct {
	key   string
	value string
	prev  *Node
	next  *Node
}

type LRUCache struct {
	capacity int
	cache    map[string]*Node
	head     *Node
	tail     *Node
}

func NewLRUCache(capacity int) *LRUCache {
	return &LRUCache{
		capacity: capacity,
		cache:    make(map[string]*Node),
		head:     nil,
		tail:     nil,
	}
}

func (lru *LRUCache) Get(key string) string {
	node, exists := lru.cache[key]
	if !exists {
		return "-1"
	}
	lru.moveToFront(node)
	return node.value
}

func (lru *LRUCache) Put(key, value string) {
	node, exists := lru.cache[key]
	if exists {
		node.value = value
		lru.moveToFront(node)
		return
	}

	if lru.capacity == 0 {
		return
	}

	newNode := &Node{key: key, value: value}
	lru.cache[key] = newNode

	if len(lru.cache) > lru.capacity {
		lru.evict()
	}

	lru.addToFront(newNode)
}

func (lru *LRUCache) addToFront(node *Node) {
	node.prev = nil
	node.next = lru.head
	if lru.head != nil {
		lru.head.prev = node
	}
	lru.head = node
	if lru.tail == nil {
		lru.tail = node
	}
}

func (lru *LRUCache) removeNode(node *Node) {
	if node.prev != nil {
		node.prev.next = node.next
	} else {
		lru.head = node.next
	}
	if node.next != nil {
		node.next.prev = node.prev
	} else {
		lru.tail = node.prev
	}
}

func (lru *LRUCache) moveToFront(node *Node) {
	lru.removeNode(node)
	lru.addToFront(node)
}

func (lru *LRUCache) evict() {
	if lru.tail == nil {
		return
	}
	delete(lru.cache, lru.tail.key)
	lru.removeNode(lru.tail)
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		return
	}

	capacity, err := strconv.Atoi(strings.TrimSpace(scanner.Text()))
	if err != nil {
		return
	}

	lru := NewLRUCache(capacity)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.SplitN(line, " ", 3)
		if len(parts) < 2 {
			continue
		}

		command := parts[0]
		key := parts[1]

		switch command {
		case "GET":
			if len(parts) < 2 {
				continue
			}
			fmt.Println(lru.Get(key))
		case "PUT":
			if len(parts) < 3 {
				continue
			}
			value := parts[2]
			lru.Put(key, value)
		}
	}
}
