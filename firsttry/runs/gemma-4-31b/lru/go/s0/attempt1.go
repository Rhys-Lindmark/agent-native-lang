package main

import (
	"bufio"
	"container/list"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// entry stores the key-value pair in the list
type entry struct {
	key   string
	value string
}

type LRUCache struct {
	capacity int
	cache    map[string]*list.Element
	list     *list.List
}

func NewLRUCache(capacity int) *LRUCache {
	return &LRUCache{
		capacity: capacity,
		cache:    make(map[string]*list.Element),
		list:     list.New(),
	}
}

func (lru *LRUCache) Get(key string) string {
	if lru.capacity <= 0 {
		return "-1"
	}
	if elem, ok := lru.cache[key]; ok {
		lru.list.MoveToFront(elem)
		return elem.Value.(*entry).value
	}
	return "-1"
}

func (lru *LRUCache) Put(key, value string) {
	if lru.capacity <= 0 {
		return
	}

	if elem, ok := lru.cache[key]; ok {
		lru.list.MoveToFront(elem)
		elem.Value.(*entry).value = value
		return
	}

	if lru.list.Len() >= lru.capacity {
		oldest := lru.list.Back()
		if oldest != nil {
			delete(lru.cache, oldest.Value.(*entry).key)
			lru.list.Remove(oldest)
		}
	}

	newEntry := &entry{key, value}
	element := lru.list.PushFront(newEntry)
	lru.cache[key] = element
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
		return
	}

	lru := NewLRUCache(capacity)

	// Process commands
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
				fmt.Println(lru.Get(parts[1]))
			}
		case "PUT":
			if len(parts) >= 3 {
				lru.Put(parts[1], parts[2])
			}
		}
	}
}
