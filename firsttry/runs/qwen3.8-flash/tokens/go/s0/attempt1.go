package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func isLetter(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_'
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

func isAlnumOrUnderscore(c byte) bool {
	return isLetter(c) || isDigit(c)
}

func tokenizeLine(line string) []string {
	var tokens []string
	i := 0
	n := len(line)

	for i < n {
		c := line[i]

		// Skip spaces and tabs
		if c == ' ' || c == '\t' {
			i++
			continue
		}

		col := i + 1 // 1-based column

		// ID: starts with letter or underscore
		if isLetter(c) {
			start := i
			i++
			for i < n && isAlnumOrUnderscore(line[i]) {
				i++
			}
			tokens = append(tokens, fmt.Sprintf("ID:%s", line[start:i]))
			continue
		}

		// INT: starts with digit
		if isDigit(c) {
			start := i
			i++
			for i < n && isDigit(line[i]) {
				i++
			}
			// Check if immediately followed by letter or underscore -> error at first digit's column
			if i < n && (isLetter(line[i])) {
				return []string{fmt.Sprintf("ERR %d", col)}
			}
			tokens = append(tokens, fmt.Sprintf("INT:%s", line[start:i]))
			continue
		}

		// STR: starts with double quote
		if c == '"' {
			start := i
			i++ // skip opening quote
			valid := true
			errCol := col
			for i < n {
				ch := line[i]
				if ch == '"' {
					i++ // include closing quote
					break
				}
				if ch == '\\' {
					// Backslash must be followed by ", \, n, or t
					if i+1 >= n {
						// Missing escape character - this would be an incomplete string, but let's check for missing closing quote first
						// Actually, the spec says: a backslash must be followed by one of ", \, n, t. Any other char after backslash is error at backslash's column.
						// If we're at end of line after backslash, there's no following char. But also missing closing quote.
						// The error priority: "missing closing quote is an error at the opening quote's column" vs "any other character after a backslash is an error at the backslash's column".
						// Let me re-read: "Inside, a backslash must be followed by one of ", \, n or t (an escape); any other character after a backslash is an error at the backslash's column."
						// If backslash is last char, there is no following character. This might be considered as invalid escape? Or missing closing quote?
						// Typically, if we hit end of line without closing quote, that's missing closing quote error.
						// But if we see \ at end, it's ambiguous. Let's treat hitting end of line while in string as missing closing quote error at opening quote column.
						// However, the backslash rule says "followed by" - if nothing follows, it's not followed by valid escape. But also no closing quote.
						// I'll handle: if we reach end of line inside string, it's missing closing quote error at opening quote column.
						valid = false
						errCol = start + 1 // opening quote column (1-based), start is 0-based index of "
						break
					}
					next := line[i+1]
					if next != '"' && next != '\\' && next != 'n' && next != 't' {
						// Error at backslash's column
						valid = false
						errCol = i + 1 // backslash column (1-based)
						break
					}
					i += 2 // skip backslash and escape char
					continue
				}
				i++
			}
			if !valid {
				return []string{fmt.Sprintf("ERR %d", errCol)}
			}
			if i > n {
				// Shouldn't happen given loop structure
				return []string{fmt.Sprintf("ERR %d", start+1)}
			}
			// Check if we actually found closing quote
			if i > n || (i <= n && line[i-1] != '"') {
				// We exited loop without finding closing quote (reached end of line)
				return []string{fmt.Sprintf("ERR %d", start+1)}
			}
			tokens = append(tokens, fmt.Sprintf("STR:%s", line[start:i]))
			continue
		}

		// OP: longest match among multi-char operators
		if i+1 < n {
			twoChar := line[i : i+2]
			switch twoChar {
			case "==", "!=", "<=", ">=", "&&", "||":
				tokens = append(tokens, fmt.Sprintf("OP:%s", twoChar))
				i += 2
				continue
			}
		}

		// Single char operators
		singleOps := "+-*/<>=!(){};"
		if strings.IndexByte(singleOps, c) != -1 {
			tokens = append(tokens, fmt.Sprintf("OP:%c", c))
			i++
			continue
		}

		// Any other character is an error
		return []string{fmt.Sprintf("ERR %d", col)}
	}

	return tokens
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		// Check if empty or only spaces/tabs
		trimmed := strings.TrimRight(line, " \t")
		if trimmed == "" {
			continue
		}

		tokens := tokenizeLine(line)
		fmt.Println(strings.Join(tokens, " "))
	}
	os.Exit(0)
}
