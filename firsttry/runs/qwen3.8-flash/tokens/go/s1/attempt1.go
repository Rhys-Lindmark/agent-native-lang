package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func isLetter(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

func isIDStart(c byte) bool {
	return isLetter(c) || c == '_'
}

func isIDChar(c byte) bool {
	return isLetter(c) || isDigit(c) || c == '_'
}

// tokenizeLine returns the token string or an error message "ERR <col>"
func tokenizeLine(line string) string {
	i := 0
	n := len(line)
	var tokens []string

	for i < n {
		c := line[i]

		// Skip spaces and tabs
		if c == ' ' || c == '\t' {
			i++
			continue
		}

		startCol := i + 1 // 1-based column of the start of this token

		// ID: letter or _ followed by letters, digits, _
		if isIDStart(c) {
			j := i + 1
			for j < n && isIDChar(line[j]) {
				j++
			}
			tokens = append(tokens, fmt.Sprintf("ID:%s", line[i:j]))
			i = j
			continue
		}

		// INT: one or more digits
		if isDigit(c) {
			j := i + 1
			for j < n && isDigit(line[j]) {
				j++
			}
			// Check if immediately followed by a letter or _
			if j < n && (isLetter(line[j]) || line[j] == '_') {
				return fmt.Sprintf("ERR %d", startCol)
			}
			tokens = append(tokens, fmt.Sprintf("INT:%s", line[i:j]))
			i = j
			continue
		}

		// STR: starts with "
		if c == '"' {
			// Find closing quote, handling escapes
			j := i + 1
			valid := true
			for j < n {
				ch := line[j]
				if ch == '\\' {
					// Must be followed by one of ", \, n, t
					if j+1 >= n {
						// Backslash at end of line - error at backslash's column
						return fmt.Sprintf("ERR %d", j+1)
					}
					nextCh := line[j+1]
					if nextCh != '"' && nextCh != '\\' && nextCh != 'n' && nextCh != 't' {
						// Invalid escape - error at backslash's column
						return fmt.Sprintf("ERR %d", j+1)
					}
					j += 2 // skip backslash and escaped char
				} else if ch == '"' {
					// Found closing quote
					break
				} else {
					j++
				}
			}
			if j >= n {
				// Missing closing quote - error at opening quote's column
				return fmt.Sprintf("ERR %d", startCol)
			}
			// Include the closing quote
			tokenText := line[i : j+1]
			tokens = append(tokens, fmt.Sprintf("STR:%s", tokenText))
			i = j + 1
			continue
		}

		// OP: longest match among two-char ops, then single-char ops
		matched := false
		if i+1 < n {
			two := line[i : i+2]
			switch two {
			case "==", "!=", "<=", ">=", "&&", "||":
				tokens = append(tokens, fmt.Sprintf("OP:%s", two))
				i += 2
				matched = true
			}
		}
		if !matched {
			singleOps := "+-*/<>=!(){};"
			found := false
			for _, op := range singleOps {
				if c == op {
					tokens = append(tokens, fmt.Sprintf("OP:%c", c))
					i++
					found = true
					break
				}
			}
			if !found {
				// Any other character is an error at its column
				return fmt.Sprintf("ERR %d", startCol)
			}
		}
	}

	return strings.Join(tokens, " ")
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		// Skip lines that are empty or contain only spaces and tabs
		trimmed := strings.TrimRight(line, " \t")
		if trimmed == "" {
			continue
		}
		result := tokenizeLine(line)
		fmt.Println(result)
	}
	os.Exit(0)
}
