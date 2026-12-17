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

func (c *LRUCache) Get(key string) string {
	if c.capacity == 0 {
		return "-1"
	}

	node, exists := c.cache[key]
	if !exists {
		return "-1"
	}

	c.moveToFront(node)
	return node.value
}

func (c *LRUCache) Put(key, value string) {
	if c.capacity == 0 {
		return
	}

	node, exists := c.cache[key]
	if exists {
		node.value = value
		c.moveToFront(node)
		return
	}

	newNode := &Node{key: key, value: value}
	c.cache[key] = newNode
	c.addToFront(newNode)

	if len(c.cache) > c.capacity {
		c.evict()
	}
}

func (c *LRUCache) addToFront(node *Node) {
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

func (c *LRUCache) moveToFront(node *Node) {
	if node == c.head {
		return
	}

	if node == c.tail {
		c.tail = node.prev
	}

	if node.prev != nil {
		node.prev.next = node.next
	}
	if node.next != nil {
		node.next.prev = node.prev
	}

	node.prev = nil
	node.next = c.head
	c.head.prev = node
	c.head = node
}

func (c *LRUCache) evict() {
	if c.tail == nil {
		return
	}

	delete(c.cache, c.tail.key)
	if c.tail.prev != nil {
		c.tail.prev.next = nil
	}
	c.tail = c.tail.prev

	if c.tail == nil {
		c.head = nil
	}
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		return
	}

	capacity, err := strconv.Atoi(strings.TrimSpace(scanner.Text()))
	if err != nil {
		fmt.Fprintln(os.Stderr, "ERR")
		os.Exit(0)
	}

	cache := NewLRUCache(capacity)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Split(line, " ")
		if len(parts) < 1 {
			continue
		}

		command := parts[0]
		switch command {
		case "GET":
			if len(parts) < 2 {
				fmt.Fprintln(os.Stderr, "ERR")
				continue
			}
			key := parts[1]
			fmt.Println(cache.Get(key))
		case "PUT":
			if len(parts) < 3 {
				fmt.Fprintln(os.Stderr, "ERR")
				continue
			}
			key := parts[1]
			value := parts[2]
			cache.Put(key, value)
		default:
			fmt.Fprintln(os.Stderr, "ERR")
		}
	}

	if err := scanner.Err(); err != nil {
		fmt.Fprintln(os.Stderr, "ERR")
	}
	os.Exit(0)
}
