package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

// LRUNode represents a node in the doubly linked list for LRU cache.
type LRUNode struct {
	key   string
	value string
	prev  *LRUNode
	next  *LRUNode
}

// LRUCache implements an LRU cache using a hash map and a doubly linked list.
type LRUCache struct {
	capacity int
	cache    map[string]*LRUNode
	head     *LRUNode // Most recently used
	tail     *LRUNode // Least recently used
	size     int
}

// NewLRUCache creates a new LRU cache with the given capacity.
func NewLRUCache(capacity int) *LRUCache {
	return &LRUCache{
		capacity: capacity,
		cache:    make(map[string]*LRUNode),
		head:     nil,
		tail:     nil,
		size:     0,
	}
}

// addToFront adds a node to the front of the linked list (most recently used).
func (c *LRUCache) addToFront(node *LRUNode) {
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

// removeNode removes a node from the linked list.
func (c *LRUNode) removeFromList() {}

// removeNodeFromList removes a node from the linked list.
func (c *LRUCache) removeNodeFromList(node *LRUNode) {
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

// Get retrieves the value for key k. Returns -1 if not found.
func (c *LRUCache) Get(k string) string {
	if c.capacity <= 0 {
		return "-1"
	}
	node, ok := c.cache[k]
	if !ok {
		return "-1"
	}
	// Move to front (most recently used)
	c.removeNodeFromList(node)
	c.addToFront(node)
	return node.value
}

// Put stores key-value pair and makes it most recently used.
func (c *LRUCache) Put(k, v string) {
	if c.capacity <= 0 {
		return
	}
	node, ok := c.cache[k]
	if ok {
		// Update value and move to front
		node.value = v
		c.removeNodeFromList(node)
		c.addToFront(node)
	} else {
		// Create new node
		newNode := &LRUNode{key: k, value: v}
		c.cache[k] = newNode
		c.addToFront(newNode)
		c.size++
		// Evict least recently used if over capacity
		if c.size > c.capacity {
			lru := c.tail
			if lru != nil {
				c.removeNodeFromList(lru)
				delete(c.cache, lru.key)
				c.size--
			}
		}
	}
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	// Read capacity
	line, err := reader.ReadString('\n')
	if err != nil {
		fmt.Fprintln(writer, "ERR")
		os.Exit(0)
	}
	line = strings.TrimSpace(line)
	var capacity int
	_, err = fmt.Sscanf(line, "%d", &capacity)
	if err != nil {
		fmt.Fprintln(writer, "ERR")
		os.Exit(0)
	}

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
			if len(parts) < 2 {
				continue
			}
			k := parts[1]
			result := cache.Get(k)
			fmt.Fprintln(writer, result)
		case "PUT":
			if len(parts) < 3 {
				continue
			}
			k := parts[1]
			v := parts[2]
			cache.Put(k, v)
		default:
			// Unknown command, ignore or handle as needed
			continue
		}
	}
}
