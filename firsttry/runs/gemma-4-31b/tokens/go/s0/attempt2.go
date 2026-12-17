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
		if isBlank(line) {
			continue
		}

		tokens, errCol := tokenize(line)
		if errCol != 0 {
			fmt.Printf("ERR %d\n", errCol)
		} else {
			for i, t := range tokens {
				if i > 0 {
					fmt.Print(" ")
				}
				fmt.Printf("%s:%s", t.kind, t.text)
			}
			fmt.Println()
		}
	}
}

func isBlank(s string) bool {
	for _, r := range s {
		if r != ' ' && r != '\t' {
			return false
		}
	}
	return true
}

type token struct {
	kind string
	text string
}

func tokenize(line string) ([]token, int) {
	var tokens []token
	i := 0
	n := len(line)

	for i < n {
		// Skip whitespace
		if line[i] == ' ' || line[i] == '\t' {
			i++
			continue
		}

		col := i + 1
		char := line[i]

		// ID
		if isLetterOrUnderscore(char) {
			start := i
			for i < n && (isLetterOrDigitOrUnderscore(line[i])) {
				i++
			}
			tokens = append(tokens, token{"ID", line[start:i]})
			continue
		}

		// INT
		if isDigit(char) {
			start := i
			for i < n && isDigit(line[i]) {
				i++
			}
			// Check for invalid suffix (digit immediately followed by letter/underscore)
			if i < n && isLetterOrUnderscore(line[i]) {
				return nil, col
			}
			tokens = append(tokens, token{"INT", line[start:i]})
			continue
		}

		// STR
		if char == '"' {
			start := i
			i++ // skip opening quote
			for i < n && line[i] != '"' {
				if line[i] == '\\' {
					if i+1 >= n {
						// Backslash at end of line inside string is an error
						// The loop will terminate and trigger the "missing closing quote" error
						i++
						continue
					}
					next := line[i+1]
					if next == '"' || next == '\\' || next == 'n' || next == 't' {
						i += 2
						continue
					} else {
						return nil, (i + 1) // Error at the backslash's column
					}
				}
				i++
			}
			if i >= n {
				return nil, col // Missing closing quote
			}
			i++ // skip closing quote
			tokens = append(tokens, token{"STR", line[start:i]})
			continue
		}

		// OP
		op, length := matchOp(line, i)
		if length > 0 {
			tokens = append(tokens, token{"OP", op})
			i += length
			continue
		}

		// Error
		return nil, col
	}

	return tokens, 0
}

func isLetterOrUnderscore(c byte) bool {
	return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_'
}

func isLetterOrDigitOrUnderscore(c byte) bool {
	return isLetterOrUnderscore(c) || isDigit(c)
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

func matchOp(line string, i int) (string, int) {
	n := len(line)
	// Check 2-character operators first (Longest Match)
	if i+1 < n {
		two := line[i : i+2]
		switch two {
		case "==", "!=", "<=", ">=", "&&", "||":
			return two, 2
		}
	}
	// Check 1-character operators
	if i < n {
		one := line[i : i+1]
		switch one {
		case "+", "-", "*", "/", "<", ">", "=", "!", "(", ")", "{", "}", ";":
			return one, 1
		}
	}
	return "", 0
}
