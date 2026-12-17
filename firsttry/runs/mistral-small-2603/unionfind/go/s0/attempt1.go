package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type DSU struct {
	parent []int
	size   []int
	count  int
}

func NewDSU(n int) *DSU {
	dsu := &DSU{
		parent: make([]int, n+1), // 1-based indexing
		size:   make([]int, n+1),
		count:  n,
	}
	for i := 1; i <= n; i++ {
		dsu.parent[i] = i
		dsu.size[i] = 1
	}
	return dsu
}

func (dsu *DSU) Find(x int) int {
	if dsu.parent[x] != x {
		dsu.parent[x] = dsu.Find(dsu.parent[x])
	}
	return dsu.parent[x]
}

func (dsu *DSU) Union(a, b int) {
	rootA := dsu.Find(a)
	rootB := dsu.Find(b)
	if rootA == rootB {
		return
	}
	if dsu.size[rootA] < dsu.size[rootB] {
		rootA, rootB = rootB, rootA
	}
	dsu.parent[rootB] = rootA
	dsu.size[rootA] += dsu.size[rootB]
	dsu.count--
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		return
	}
	n, err := strconv.Atoi(scanner.Text())
	if err != nil {
		return
	}
	if n < 1 || n > 200000 {
		return
	}

	dsu := NewDSU(n)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Split(line, " ")
		if len(parts) == 0 {
			continue
		}

		cmd := parts[0]
		switch cmd {
		case "U":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			a, err1 := strconv.Atoi(parts[1])
			b, err2 := strconv.Atoi(parts[2])
			if err1 != nil || err2 != nil || a < 1 || a > n || b < 1 || b > n {
				fmt.Println("ERR")
				continue
			}
			dsu.Union(a, b)
		case "Q":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			a, err1 := strconv.Atoi(parts[1])
			b, err2 := strconv.Atoi(parts[2])
			if err1 != nil || err2 != nil || a < 1 || a > n || b < 1 || b > n {
				fmt.Println("ERR")
				continue
			}
			if dsu.Find(a) == dsu.Find(b) {
				fmt.Println("YES")
			} else {
				fmt.Println("NO")
			}
		case "S":
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			a, err := strconv.Atoi(parts[1])
			if err != nil || a < 1 || a > n {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(dsu.size[dsu.Find(a)])
		case "C":
			if len(parts) != 1 {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(dsu.count)
		default:
			fmt.Println("ERR")
		}
	}
}
