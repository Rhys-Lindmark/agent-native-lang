package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if len(line) == 0 {
			continue
		}
		depth := 0
		maxDepth := 0
		stack := make([]rune, 0, len(line))
		col := 0
		errCol := -1

		for i, ch := range line {
			col = i + 1
			switch ch {
			case '(', '[', '{', '<':
				stack = append(stack, ch)
				depth++
				if depth > maxDepth {
					maxDepth = depth
				}
			case ')', ']', '}', '>':
				if len(stack) == 0 {
					errCol = col
					break
				}
				top := stack[len(stack)-1]
				stack = stack[:len(stack)-1]
				depth--
				switch ch {
				case ')':
					if top != '(' {
						errCol = col
					}
				case ']':
					if top != '[' {
						errCol = col
					}
				case '}':
					if top != '{' {
						errCol = col
					}
				case '>':
					if top != '<' {
						errCol = col
					}
				}
				if errCol != -1 {
					break
				}
			}
			if errCol != -1 {
				break
			}
		}

		if errCol != -1 {
			fmt.Printf("ERR %d\n", errCol)
		} else if len(stack) > 0 {
			fmt.Printf("ERR %d\n", col)
		} else {
			fmt.Printf("OK %d\n", maxDepth)
		}
	}
}
