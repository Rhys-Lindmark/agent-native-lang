package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// DSU implements a Disjoint Set Union with path compression and union by size.
type DSU struct {
	parent []int
	size   []int
	groups int
}

func NewDSU(n int) *DSU {
	parent := make([]int, n+1)
	size := make([]int, n+1)
	for i := 1; i <= n; i++ {
		parent[i] = i
		size[i] = 1
	}
	return &DSU{
		parent: parent,
		size:   size,
		groups: n,
	}
}

func (d *DSU) Find(i int) int {
	if d.parent[i] == i {
		return i
	}
	d.parent[i] = d.Find(d.parent[i])
	return d.parent[i]
}

func (d *DSU) Union(i, j int) {
	rootI := d.Find(i)
	rootJ := d.Find(j)
	if rootI != rootJ {
		// Union by size
		if d.size[rootI] < d.size[rootJ] {
			rootI, rootJ = rootJ, rootI
		}
		d.parent[rootJ] = rootI
		d.size[rootI] += d.size[rootJ]
		d.groups--
	}
}

func (d *DSU) GetSize(i int) int {
	return d.size[d.Find(i)]
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	// Read N
	if !scanner.Scan() {
		return
	}
	nStr := strings.TrimSpace(scanner.Text())
	if nStr == "" {
		return
	}
	n, err := strconv.Atoi(nStr)
	if err != nil {
		return
	}

	dsu := NewDSU(n)

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		fields := strings.Fields(line)
		if len(fields) == 0 {
			continue
		}

		cmd := fields[0]

		switch cmd {
		case "U":
			if len(fields) < 3 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			a, errA := strconv.ParseInt(fields[1], 10, 64)
			b, errB := strconv.ParseInt(fields[2], 10, 64)
			if errA != nil || errB != nil || a < 1 || a > int64(n) || b < 1 || b > int64(n) {
				fmt.Fprintln(writer, "ERR")
			} else {
				dsu.Union(int(a), int(b))
			}

		case "Q":
			if len(fields) < 3 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			a, errA := strconv.ParseInt(fields[1], 10, 64)
			b, errB := strconv.ParseInt(fields[2], 10, 64)
			if errA != nil || errB != nil || a < 1 || a > int64(n) || b < 1 || b > int64(n) {
				fmt.Fprintln(writer, "ERR")
			} else {
				if dsu.Find(int(a)) == dsu.Find(int(b)) {
					fmt.Fprintln(writer, "YES")
				} else {
					fmt.Fprintln(writer, "NO")
				}
			}

		case "S":
			if len(fields) < 2 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			a, errA := strconv.ParseInt(fields[1], 10, 64)
			if errA != nil || a < 1 || a > int64(n) {
				fmt.Fprintln(writer, "ERR")
			} else {
				fmt.Fprintln(writer, dsu.GetSize(int(a)))
			}

		case "C":
			fmt.Fprintln(writer, dsu.groups)

		default:
			// The task implies standard commands, but handle unknowns as ERR if needed.
			// Based on spec, we only handle U, Q, S, C.
		}
	}
}
