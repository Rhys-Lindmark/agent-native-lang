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
	rank   []int
	size   []int
	count  int
}

func NewDSU(n int) *DSU {
	d := &DSU{
		parent: make([]int, n+1),
		rank:   make([]int, n+1),
		size:   make([]int, n+1),
		count:  n,
	}
	for i := 1; i <= n; i++ {
		d.parent[i] = i
		d.rank[i] = 0
		d.size[i] = 1
	}
	return d
}

func (d *DSU) Find(x int) int {
	if d.parent[x] != x {
		d.parent[x] = d.Find(d.parent[x])
	}
	return d.parent[x]
}

func (d *DSU) Union(a, b int) {
	ra := d.Find(a)
	rb := d.Find(b)
	if ra == rb {
		return
	}
	if d.rank[ra] < d.rank[rb] {
		ra, rb = rb, ra
	}
	d.parent[rb] = ra
	d.size[ra] += d.size[rb]
	if d.rank[ra] == d.rank[rb] {
		d.rank[ra]++
	}
	d.count--
}

func (d *DSU) Connected(a, b int) bool {
	return d.Find(a) == d.Find(b)
}

func (d *DSU) SizeOf(x int) int {
	return d.size[d.Find(x)]
}

func (d *DSU) GroupCount() int {
	return d.count
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	line, err := reader.ReadString('\n')
	if err != nil {
		return
	}
	line = strings.TrimSpace(line)
	n, err := strconv.Atoi(line)
	if err != nil || n < 1 {
		return
	}

	dsu := NewDSU(n)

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
		if len(parts) == 0 {
			continue
		}

		cmd := parts[0]

		switch cmd {
		case "U":
			if len(parts) != 3 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			a, errA := strconv.ParseInt(parts[1], 10, 64)
			b, errB := strconv.ParseInt(parts[2], 10, 64)
			if errA != nil || errB != nil {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			if a < 1 || a > int64(n) || b < 1 || b > int64(n) {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			dsu.Union(int(a), int(b))

		case "Q":
			if len(parts) != 3 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			a, errA := strconv.ParseInt(parts[1], 10, 64)
			b, errB := strconv.ParseInt(parts[2], 10, 64)
			if errA != nil || errB != nil {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			if a < 1 || a > int64(n) || b < 1 || b > int64(n) {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			if dsu.Connected(int(a), int(b)) {
				fmt.Fprintln(writer, "YES")
			} else {
				fmt.Fprintln(writer, "NO")
			}

		case "S":
			if len(parts) != 2 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			a, errA := strconv.ParseInt(parts[1], 10, 64)
			if errA != nil {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			if a < 1 || a > int64(n) {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			fmt.Fprintln(writer, dsu.SizeOf(int(a)))

		case "C":
			if len(parts) != 1 {
				fmt.Fprintln(writer, "ERR")
				continue
			}
			fmt.Fprintln(writer, dsu.GroupCount())

		default:
			fmt.Fprintln(writer, "ERR")
		}
	}
}
