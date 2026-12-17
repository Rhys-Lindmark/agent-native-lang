package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type UnionFind struct {
	parent []int
	size   []int
	count  int
}

func NewUnionFind(n int) *UnionFind {
	parent := make([]int, n+1)
	size := make([]int, n+1)
	for i := 1; i <= n; i++ {
		parent[i] = i
		size[i] = 1
	}
	return &UnionFind{
		parent: parent,
		size:   size,
		count:  n,
	}
}

func (uf *UnionFind) Find(x int) int {
	if uf.parent[x] != x {
		uf.parent[x] = uf.Find(uf.parent[x])
	}
	return uf.parent[x]
}

func (uf *UnionFind) Union(a, b int) {
	rootA := uf.Find(a)
	rootB := uf.Find(b)
	if rootA != rootB {
		if uf.size[rootA] < uf.size[rootB] {
			rootA, rootB = rootB, rootA
		}
		uf.parent[rootB] = rootA
		uf.size[rootA] += uf.size[rootB]
		uf.count--
	}
}

func (uf *UnionFind) SameGroup(a, b int) bool {
	return uf.Find(a) == uf.Find(b)
}

func (uf *UnionFind) GroupSize(a int) int {
	return uf.size[uf.Find(a)]
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		return
	}
	line := strings.TrimSpace(scanner.Text())
	N, err := strconv.Atoi(line)
	if err != nil {
		return
	}

	uf := NewUnionFind(N)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		parts := strings.Fields(line)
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
			if err1 != nil || err2 != nil {
				fmt.Println("ERR")
				continue
			}
			if a < 1 || a > N || b < 1 || b > N {
				fmt.Println("ERR")
				continue
			}
			uf.Union(a, b)

		case "Q":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			a, err1 := strconv.Atoi(parts[1])
			b, err2 := strconv.Atoi(parts[2])
			if err1 != nil || err2 != nil {
				fmt.Println("ERR")
				continue
			}
			if a < 1 || a > N || b < 1 || b > N {
				fmt.Println("ERR")
				continue
			}
			if uf.SameGroup(a, b) {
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
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			if a < 1 || a > N {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(uf.GroupSize(a))

		case "C":
			if len(parts) != 1 {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(uf.count)

		default:
			fmt.Println("ERR")
		}
	}
}
