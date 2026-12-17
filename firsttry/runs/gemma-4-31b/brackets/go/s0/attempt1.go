package main

import (
	"bufio"
	"fmt"
	"os"
)

type bracket struct {
	char   rune
	column int
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	
	// Map for closing to opening brackets
	pairs := map[rune]rune{
		')': '(',
		']': '[',
		'}': '{',
		'>': '<',
	}
	
	// Map for opening brackets
	openers := map[rune]bool{
		'(': true,
		'[': true,
		'{': true,
		'<': true,
	}

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}

		var stack []bracket
		maxDepth := 0
		errCol := 0
		foundErr := false

		for col, char := range line {
			column := col + 1
			
			if openers[char] {
				stack = append(stack, bracket{char, column})
				if len(stack) > maxDepth {
					maxDepth = len(stack)
				}
			} else if opener, isCloser := pairs[char]; isCloser {
				if len(stack) == 0 || stack[len(stack)-1].char != opener {
					errCol = column
					foundErr = true
					break
				}
				// Pop the stack
				stack = stack[:len(stack)-1]
			}
		}

		if foundErr {
			fmt.Printf("ERR %d\n", errCol)
		} else if len(stack) > 0 {
			// If scan ends with unclosed openers, use the column of the most recent one
			fmt.Printf("ERR %d\n", stack[len(stack)-1].column)
		} else {
			fmt.Printf("OK %d\n", maxDepth)
		}
	}

	if err := scanner.Err(); err != nil {
		os.Exit(0)
	}
}
