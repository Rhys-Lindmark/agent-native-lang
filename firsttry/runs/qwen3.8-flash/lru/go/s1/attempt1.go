package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

type lruNode struct {
	key   string
	value string
	prev  *lruNode
	next  *lruNode
}

type LRUCache struct {
	capacity int
	size     int
	nodes    map[string]*lruNode
	head     *lruNode // most recently used
	tail     *lruNode // least recently used
}

func NewLRUCache(capacity int) *LRUCache {
	return &LRUCache{
		capacity: capacity,
		size:     0,
		nodes:    make(map[string]*lruNode),
		head:     nil,
		tail:     nil,
	}
}

func (c *LRUCache) removeNode(node *lruNode) {
	if node.prev != nil {
		node.prev.next = node.next
	} else {
		c.head = node.next
	}
	if node.next != nil {
		node.next.prev = node.prev
	} else {
		c.tail = node.prev
	}
	node.prev = nil
	node.next = nil
}

func (c *LRUCache) addToFront(node *lruNode) {
	node.prev = nil
	node.next = c.head
	if c.head != nil {
		c.head.prev = node
	}
	c.head = node
	if c.tail == nil {
		c.tail = node
	}
}

func (c *LRUCache) Get(key string) string {
	if c.capacity == 0 {
		return "-1"
	}
	node, ok := c.nodes[key]
	if !ok {
		return "-1"
	}
	// Move to front (most recently used)
	c.removeNode(node)
	c.addToFront(node)
	return node.value
}

func (c *LRUCache) Put(key, value string) {
	if c.capacity == 0 {
		return
	}
	if node, ok := c.nodes[key]; ok {
		// Update existing key
		node.value = value
		c.removeNode(node)
		c.addToFront(node)
		return
	}
	// Insert new key
	if c.size >= c.capacity {
		// Evict least recently used (tail)
		evict := c.tail
		if evict != nil {
			c.removeNode(evict)
			delete(c.nodes, evict.key)
			c.size--
		}
	}
	newNode := &lruNode{key: key, value: value}
	c.nodes[key] = newNode
	c.addToFront(newNode)
	c.size++
}

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read capacity
	line, err := reader.ReadString('\n')
	if err != nil && line == "" {
		os.Exit(0)
	}
	line = strings.TrimSpace(line)
	var capacity int
	fmt.Sscanf(line, "%d", &capacity)

	cache := NewLRUCache(capacity)

	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			break
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}

		parts := strings.Fields(line)
		if len(parts) < 2 {
			continue
		}

		cmd := parts[0]
		switch cmd {
		case "GET":
			key := parts[1]
			result := cache.Get(key)
			fmt.Println(result)
		case "PUT":
			if len(parts) < 3 {
				continue
			}
			key := parts[1]
			value := parts[2]
			cache.Put(key, value)
		}
	}

	os.Exit(0)
}
