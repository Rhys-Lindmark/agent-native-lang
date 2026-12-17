package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	scanner := bufio.NewScanner(reader)
	for scanner.Scan() {
		line := scanner.Text()
		if len(line) == 0 {
			continue
		}
		result, errCol := checkLine(line)
		if result == "OK" {
			fmt.Printf("OK %d\n", errCol) // errCol holds max depth in OK case
		} else {
			fmt.Printf("ERR %d\n", errCol)
		}
	}
	os.Exit(0)
}

// checkLine returns ("OK", maxDepth) or ("ERR", errorColumn)
func checkLine(s string) (string, int) {
	var stack []byte   // stores opening brackets
	var stackCols []int // stores column numbers (1-based) of opening brackets
	maxDepth := 0

	pairs := map[byte]byte{
		')': '(',
		']': '[',
		'}': '{',
		'>': '<',
	}
	openers := map[byte]bool{
		'(': true,
		'[': true,
		'{': true,
		'<': true,
	}

	for i, ch := range []byte(s) {
		col := i + 1 // 1-based column

		if openers[ch] {
			stack = append(stack, ch)
			stackCols = append(stackCols, col)
			if len(stack) > maxDepth {
				maxDepth = len(stack)
			}
		} else if closer, ok := pairs[ch]; ok {
			// It's a closing bracket
			if len(stack) == 0 {
				return "ERR", col
			}
			top := stack[len(stack)-1]
			if top != closer {
				return "ERR", col
			}
			stack = stack[:len(stack)-1]
			stackCols = stackCols[:len(stackCols)-1]
		}
		// Other characters are ignored
	}

	if len(stack) > 0 {
		// Return the column of the most recently opened unclosed bracket
		return "ERR", stackCols[len(stackCols)-1]
	}

	return "OK", maxDepth
}
