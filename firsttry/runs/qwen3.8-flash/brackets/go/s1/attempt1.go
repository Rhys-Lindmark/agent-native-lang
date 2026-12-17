package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	scanner := bufio.NewScanner(reader)

	for scanner.Scan() {
		line := scanner.Text()
		if len(line) == 0 {
			continue
		}
		result := checkLine(line)
		fmt.Println(result)
	}
	os.Exit(0)
}

type stackItem struct {
	bracket byte
	col     int // 1-based column
}

func checkLine(s string) string {
	var stack []stackItem
	maxDepth := 0
	closingToOpening := map[byte]byte{
		')': '(',
		']': '[',
		'}': '{',
		'>': '<',
	}
	openingBrackets := map[byte]bool{
		'(': true,
		'[': true,
		'{': true,
		'<': true,
	}

	for i, ch := range s {
		col := i + 1 // 1-based column
		b := byte(ch)

		if openingBrackets[b] {
			stack = append(stack, stackItem{bracket: b, col: col})
			if len(stack) > maxDepth {
				maxDepth = len(stack)
			}
		} else if closingToOpening[b] != 0 { // it's a closing bracket
			expectedOpen := closingToOpening[b]
			if len(stack) == 0 {
				return fmt.Sprintf("ERR %d", col)
			}
			top := stack[len(stack)-1]
			if top.bracket != expectedOpen {
				return fmt.Sprintf("ERR %d", col)
			}
			stack = stack[:len(stack)-1]
		}
		// ignore other characters
	}

	if len(stack) > 0 {
		// The most recently opened one that is still unclosed is at the top of the stack
		lastUnclosed := stack[len(stack)-1]
		return fmt.Sprintf("ERR %d", lastUnclosed.col)
	}

	return fmt.Sprintf("OK %d", maxDepth)
}
