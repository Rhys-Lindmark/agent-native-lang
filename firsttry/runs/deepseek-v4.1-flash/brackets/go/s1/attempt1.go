package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		if len(line) == 0 {
			continue
		}

		var stack []byte
		var cols []int
		depth := 0
		maxDepth := 0
		errCol := 0

		for i := 0; i < len(line); i++ {
			ch := line[i]
			switch ch {
			case '(', '[', '{', '<':
				stack = append(stack, ch)
				cols = append(cols, i+1)
				depth++
				if depth > maxDepth {
					maxDepth = depth
				}
			case ')', ']', '}', '>':
				if len(stack) == 0 {
					errCol = i + 1
					goto done
				}
				open := stack[len(stack)-1]
				var expected byte
				switch ch {
				case ')':
					expected = '('
				case ']':
					expected = '['
				case '}':
					expected = '{'
				case '>':
					expected = '<'
				}
				if open != expected {
					errCol = i + 1
					goto done
				}
				stack = stack[:len(stack)-1]
				cols = cols[:len(cols)-1]
				depth--
			}
		}

		if len(stack) > 0 {
			errCol = cols[len(cols)-1]
		}

	done:
		if errCol > 0 {
			fmt.Fprintf(writer, "ERR %d\n", errCol)
		} else {
			fmt.Fprintf(writer, "OK %d\n", maxDepth)
		}
	}
}
