package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	reader := bufio.NewReaderSize(os.Stdin, 1<<20)
	writer := bufio.NewWriterSize(os.Stdout, 1<<20)
	defer writer.Flush()

	line, err := reader.ReadString('\n')
	if err != nil && line == "" {
		return
	}
	line = strings.TrimSpace(line)
	if line == "" {
		return
	}
	n64, err := strconv.ParseInt(line, 10, 64)
	if err != nil || n64 < 1 || n64 > 200000 {
		return
	}
	n := int(n64)

	parent := make([]int, n+1)
	size := make([]int, n+1)
	for i := 1; i <= n; i++ {
		parent[i] = i
		size[i] = 1
	}
	groups := n

	var find func(int) int
	find = func(x int) int {
		for parent[x] != x {
			parent[x] = parent[parent[x]]
			x = parent[x]
		}
		return x
	}

	parseOperand := func(s string) (int, bool) {
		v, err := strconv.ParseInt(s, 10, 64)
		if err != nil {
			return 0, false
		}
		if v < 1 || v > int64(n) {
			return 0, false
		}
		return int(v), true
	}

	for {
		line, err = reader.ReadString('\n')
		if len(line) == 0 && err != nil {
			break
		}
		trimmed := strings.TrimRight(line, "\r\n")
		if trimmed == "" {
			if err != nil {
				break
			}
			continue
		}
		fields := strings.Split(trimmed, " ")
		cmd := fields[0]

		switch cmd {
		case "U":
			if len(fields) != 3 {
				fmt.Fprintln(writer, "ERR")
				break
			}
			a, ok1 := parseOperand(fields[1])
			b, ok2 := parseOperand(fields[2])
			if !ok1 || !ok2 {
				fmt.Fprintln(writer, "ERR")
				break
			}
			ra := find(a)
			rb := find(b)
			if ra != rb {
				if size[ra] < size[rb] {
					ra, rb = rb, ra
				}
				parent[rb] = ra
				size[ra] += size[rb]
				groups--
			}
		case "Q":
			if len(fields) != 3 {
				fmt.Fprintln(writer, "ERR")
				break
			}
			a, ok1 := parseOperand(fields[1])
			b, ok2 := parseOperand(fields[2])
			if !ok1 || !ok2 {
				fmt.Fprintln(writer, "ERR")
				break
			}
			if find(a) == find(b) {
				fmt.Fprintln(writer, "YES")
			} else {
				fmt.Fprintln(writer, "NO")
			}
		case "S":
			if len(fields) != 2 {
				fmt.Fprintln(writer, "ERR")
				break
			}
			a, ok := parseOperand(fields[1])
			if !ok {
				fmt.Fprintln(writer, "ERR")
				break
			}
			fmt.Fprintln(writer, size[find(a)])
		case "C":
			if len(fields) != 1 {
				fmt.Fprintln(writer, "ERR")
				break
			}
			fmt.Fprintln(writer, groups)
		default:
			fmt.Fprintln(writer, "ERR")
		}

		if err != nil {
			break
		}
	}
}
