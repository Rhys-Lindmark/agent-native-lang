package main

import (
	"bufio"
	"fmt"
	"os"
)

type bracket struct {
	char rune
	col  int
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	
	// Map for closing brackets to their corresponding opening brackets
	pairs := map[rune]rune{
		')': '(',
		']': '[',
		'}': '{',
		'>': '<',
	}
	
	// Map to check if a character is an opening bracket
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
		errorCol := 0
		foundError := false

		for i, char := range line {
			col := i + 1

			if openers[char] {
				stack = append(stack, bracket{char, col})
				if len(stack) > maxDepth {
					maxDepth = len(stack)
				}
			} else if opener, isCloser := pairs[char]; isCloser {
				if len(stack) == 0 || stack[len(stack)-1].char != opener {
					errorCol = col
					foundError = true
					break
				}
				// Pop the last opener
				stack = stack[:len(stack)-1]
			}
		}

		if !foundError && len(stack) > 0 {
			// If scan ends with unclosed openers, error is the most recent one
			errorCol = stack[len(stack)-1].col
			foundError = true
		}

		if foundError {
			fmt.Printf("ERR %d\n", errorCol)
		} else {
			fmt.Printf("OK %d\n", maxDepth)
		}
	}

	if err := scanner.Err(); err != nil {
		// Standard library scanner errors usually don't require 
		// specific output for this task, just exit normally.
	}
}
