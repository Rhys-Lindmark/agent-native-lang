package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	in := bufio.NewReader(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	scanner := bufio.NewScanner(in)
	// Allow long lines.
	scanner.Buffer(make([]byte, 0, 64*1024), 10*1024*1024)

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}

		type opener struct {
			ch  byte
			col int
		}
		stack := make([]opener, 0, len(line))
		maxDepth := 0
		errCol := 0

		for i := 0; i < len(line); i++ {
			c := line[i]
			switch c {
			case '(', '[', '{', '<':
				stack = append(stack, opener{c, i + 1})
				if len(stack) > maxDepth {
					maxDepth = len(stack)
				}
			case ')', ']', '}', '>':
				var want byte
				switch c {
				case ')':
					want = '('
				case ']':
					want = '['
				case '}':
					want = '{'
				case '>':
					want = '<'
				}
				if len(stack) == 0 || stack[len(stack)-1].ch != want {
					errCol = i + 1
					goto done
				}
				stack = stack[:len(stack)-1]
			}
		}

		if len(stack) > 0 {
			errCol = stack[len(stack)-1].col
		}

	done:
		if errCol != 0 {
			fmt.Fprintf(out, "ERR %d\n", errCol)
		} else {
			fmt.Fprintf(out, "OK %d\n", maxDepth)
		}
	}
}
