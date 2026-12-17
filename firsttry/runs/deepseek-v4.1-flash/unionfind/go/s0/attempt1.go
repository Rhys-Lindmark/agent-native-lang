package main

import (
	"bufio"
	"fmt"
	"os"
)

const maxN = 200000

var parent []int32
var size []int32

func find(x int32) int32 {
	root := x
	for parent[root] != root {
		root = parent[root]
	}
	for parent[x] != root {
		next := parent[x]
		parent[x] = root
		x = next
	}
	return root
}

func union(a, b int32) {
	ra := find(a)
	rb := find(b)
	if ra == rb {
		return
	}
	if size[ra] < size[rb] {
		ra, rb = rb, ra
	}
	parent[rb] = ra
	size[ra] += size[rb]
}

func main() {
	reader := bufio.NewReaderSize(os.Stdin, 1<<20)
	writer := bufio.NewWriterSize(os.Stdout, 1<<20)
	defer writer.Flush()

	// read N
	n := int32(0)
	// skip any leading whitespace/newlines
	for {
		c, err := reader.ReadByte()
		if err != nil {
			return
		}
		if c == '\n' || c == ' ' || c == '\r' || c == '\t' {
			continue
		}
		// parse number
		n = int32(c - '0')
		for {
			c, err = reader.ReadByte()
			if err != nil {
				break
			}
			if c < '0' || c > '9' {
				break
			}
			n = n*10 + int32(c-'0')
		}
		break
	}

	parent = make([]int32, n+1)
	size = make([]int32, n+1)
	for i := int32(1); i <= n; i++ {
		parent[i] = i
		size[i] = 1
	}
	groups := n

	line := make([]byte, 0, 64)
	for {
		// read a line
		line = line[:0]
		gotAny := false
		for {
			c, err := reader.ReadByte()
			if err != nil {
				break
			}
			gotAny = true
			if c == '\n' {
				break
			}
			line = append(line, c)
		}
		if !gotAny {
			break
		}
		// trim trailing \r and leading spaces
		start := 0
		end := len(line)
		for start = 0; start < end; start++ {
			if line[start] != ' ' && line[start] != '\r' && line[start] != '\t' {
				break
			}
		}
		for end = len(line); end > start; end-- {
			if line[end-1] != ' ' && line[end-1] != '\r' && line[end-1] != '\t' {
				break
			}
		}
		if start >= end {
			continue
		}
		cmd := line[start]
		start++

		if cmd == 'C' {
			fmt.Fprint(writer, groups)
			writer.WriteByte('\n')
			continue
		}

		// parse two operands (for U, Q, S)
		parseNum := func(pos int) (int64, int, bool) {
			// skip spaces
			for pos < end && line[pos] == ' ' {
				pos++
			}
			neg := false
			if pos < end && line[pos] == '-' {
				neg = true
				pos++
			}
			if pos >= end || line[pos] < '0' || line[pos] > '9' {
				return 0, pos, false
			}
			var v int64 = 0
			for pos < end && line[pos] >= '0' && line[pos] <= '9' {
				v = v*10 + int64(line[pos]-'0')
				pos++
			}
			if neg {
				v = -v
			}
			// skip spaces
			for pos < end && line[pos] == ' ' {
				pos++
			}
			return v, pos, true
		}

		a, pos, ok1 := parseNum(start)
		if !ok1 {
			// malformed; but task guarantees well-formed tokens
			fmt.Fprint(writer, "ERR\n")
			continue
		}

		if cmd == 'S' {
			if a < 1 || a > int64(n) {
				fmt.Fprint(writer, "ERR\n")
				continue
			}
			root := find(int32(a))
			fmt.Fprint(writer, int64(size[root]))
			writer.WriteByte('\n')
			continue
		}

		b, _, ok2 := parseNum(pos)
		if !ok2 {
			fmt.Fprint(writer, "ERR\n")
			continue
		}

		if a < 1 || a > int64(n) || b < 1 || b > int64(n) {
			fmt.Fprint(writer, "ERR\n")
			continue
		}

		ia := int32(a)
		ib := int32(b)

		if cmd == 'U' {
			ra := find(ia)
			rb := find(ib)
			if ra != rb {
				if size[ra] < size[rb] {
					ra, rb = rb, ra
				}
				parent[rb] = ra
				size[ra] += size[rb]
				groups--
			}
		} else if cmd == 'Q' {
			if find(ia) == find(ib) {
				fmt.Fprint(writer, "YES\n")
			} else {
				fmt.Fprint(writer, "NO\n")
			}
		}
	}
}
