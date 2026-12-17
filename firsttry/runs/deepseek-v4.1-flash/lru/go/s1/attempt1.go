package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type node struct {
	key   string
	value string
	prev  *node
	next  *node
}

type lruCache struct {
	capacity int
	items    map[string]*node
	head     *node // most recently used
	tail     *node // least recently used
}

func newLRU(capacity int) *lruCache {
	return &lruCache{
		capacity: capacity,
		items:    make(map[string]*node),
	}
}

func (c *lruCache) remove(n *node) {
	if n.prev != nil {
		n.prev.next = n.next
	} else {
		c.head = n.next
	}
	if n.next != nil {
		n.next.prev = n.prev
	} else {
		c.tail = n.prev
	}
	n.prev = nil
	n.next = nil
}

func (c *lruCache) addToFront(n *node) {
	n.prev = nil
	n.next = c.head
	if c.head != nil {
		c.head.prev = n
	}
	c.head = n
	if c.tail == nil {
		c.tail = n
	}
}

func (c *lruCache) get(key string) (string, bool) {
	n, ok := c.items[key]
	if !ok {
		return "", false
	}
	c.remove(n)
	c.addToFront(n)
	return n.value, true
}

func (c *lruCache) put(key, value string) {
	if c.capacity == 0 {
		return
	}
	if n, ok := c.items[key]; ok {
		n.value = value
		c.remove(n)
		c.addToFront(n)
		return
	}
	n := &node{key: key, value: value}
	c.items[key] = n
	c.addToFront(n)
	if len(c.items) > c.capacity {
		// evict tail
		lru := c.tail
		if lru != nil {
			c.remove(lru)
			delete(c.items, lru.key)
		}
	}
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	line, err := reader.ReadString('\n')
	if err != nil && line == "" {
		return
	}
	line = strings.TrimSpace(line)
	capacity, err := strconv.Atoi(line)
	if err != nil {
		fmt.Fprintln(writer, "ERR")
		return
	}

	cache := newLRU(capacity)

	for {
		line, err := reader.ReadString('\n')
		if len(line) == 0 && err != nil {
			break
		}
		line = strings.TrimSpace(line)
		if line == "" {
			if err != nil {
				break
			}
			continue
		}
		parts := strings.Fields(line)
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
