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
		if line == "" {
			continue
		}
		depth, maxDepth, errCol := checkLine(line)
		if errCol == 0 {
			fmt.Printf("OK %d\n", maxDepth)
		} else {
			fmt.Printf("ERR %d\n", errCol)
		}
	}
}

func checkLine(s string) (depth, maxDepth, errCol int) {
	depth = 0
	maxDepth = 0
	var stack []rune

	for i, r := range s {
		col := i + 1 // 1-based column
		switch r {
		case '(', '[', '{', '<':
			depth++
			if depth > maxDepth {
				maxDepth = depth
			}
			stack = append(stack, r)
		case ')', ']', '}', '>':
			if len(stack) == 0 {
				return depth, maxDepth, col
			}
			top := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			depth--
			switch top {
			case '(':
				if r != ')' {
					return depth, maxDepth, col
				}
			case '[':
				if r != ']' {
					return depth, maxDepth, col
				}
			case '{':
				if r != '}' {
					return depth, maxDepth, col
				}
			case '<':
				if r != '>' {
					return depth, maxDepth, col
				}
			}
		}
	}

	if len(stack) > 0 {
		return depth, maxDepth, len(s) - len(stack) + 1
	}
	return depth, maxDepth, 0
}
