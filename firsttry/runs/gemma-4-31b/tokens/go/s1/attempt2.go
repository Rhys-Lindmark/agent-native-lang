package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if strings.TrimRight(strings.TrimLeft(line, " \t"), " \t") == "" {
			continue
		}

		tokens, errCol := tokenize(line)
		if errCol != -1 {
			fmt.Printf("ERR %d\n", errCol)
		} else {
			for i, t := range tokens {
				fmt.Print(t)
				if i < len(tokens)-1 {
					fmt.Print(" ")
				}
			}
			fmt.Println()
		}
	}
}

func tokenize(line string) ([]string, int) {
	var tokens []string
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
		if (char >= 'a' && char <= 'z') || (char >= 'A' && char <= 'Z') || char == '_' {
			start := i
			i++
			for i < n && ((line[i] >= 'a' && line[i] <= 'z') || (line[i] >= 'A' && line[i] <= 'Z') || (line[i] >= '0' && line[i] <= '9') || line[i] == '_') {
				i++
			}
			tokens = append(tokens, fmt.Sprintf("ID:%s", line[start:i]))
			continue
		}

		// INT
		if char >= '0' && char <= '9' {
			start := i
			i++
			for i < n && (line[i] >= '0' && line[i] <= '9') {
				i++
			}
			// Check if followed by letter or underscore
			if i < n && ((line[i] >= 'a' && line[i] <= 'z') || (line[i] >= 'A' && line[i] <= 'Z') || line[i] == '_') {
				return nil, col
			}
			tokens = append(tokens, fmt.Sprintf("INT:%s", line[start:i]))
			continue
		}

		// STR
		if char == '"' {
			start := i
			i++ // consume opening quote
			foundClosing := false
			for i < n {
				if line[i] == '"' {
					i++
					tokens = append(tokens, fmt.Sprintf("STR:%s", line[start:i]))
					foundClosing = true
					break
				}
				if line[i] == '\\' {
					if i+1 >= n {
						return nil, col // Unterminated string (backslash at end)
					}
					esc := line[i+1]
					if esc == '"' || esc == '\\' || esc == 'n' || esc == 't' {
						i += 2
						continue
					} else {
						return nil, i + 1 // Error at the backslash's column
					}
				}
				i++
			}
			if !foundClosing {
				return nil, col // Missing closing quote
			}
			continue
		}

		// OP
		opLen := 0
		if i+1 < n {
			twoChar := line[i : i+2]
			if twoChar == "==" || twoChar == "!=" || twoChar == "<=" || twoChar == ">=" || twoChar == "&&" || twoChar == "||" {
				opLen = 2
			}
		}
		if opLen == 0 {
			singleOps := "+-*/<>=!(){};"
			if strings.ContainsAny(string(char), singleOps) {
				opLen = 1
			}
		}

		if opLen > 0 {
			tokens = append(tokens, fmt.Sprintf("OP:%s", line[i:i+opLen]))
			i += opLen
			continue
		}

		// Any other character is an error
		return nil, col
	}
	return tokens, -1
}
