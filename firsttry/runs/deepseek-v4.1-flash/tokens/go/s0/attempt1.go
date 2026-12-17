package main

import (
	"bufio"
	"fmt"
	"os"
)

func isLetter(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

func isIdentStart(c byte) bool {
	return isLetter(c) || c == '_'
}

func isIdentPart(c byte) bool {
	return isLetter(c) || isDigit(c) || c == '_'
}

func tokenize(line []byte) (string, bool) {
	var tokens []string
	i := 0
	n := len(line)
	for {
		// skip spaces and tabs
		for i < n && (line[i] == ' ' || line[i] == '\t') {
			i++
		}
		if i >= n {
			break
		}
		start := i
		c := line[i]
		if isIdentStart(c) {
			i++
			for i < n && isIdentPart(line[i]) {
				i++
			}
			tokens = append(tokens, "ID:" + string(line[start:i]))
		} else if isDigit(c) {
			i++
			for i < n && isDigit(line[i]) {
				i++
			}
			if i < n && isIdentStart(line[i]) {
				return fmt.Sprintf("ERR %d", start+1), false
			}
			tokens = append(tokens, "INT:" + string(line[start:i]))
		} else if c == '"' {
			i++
			ok := false
			for i < n {
				ch := line[i]
				if ch == '"' {
					i++
					ok = true
					break
				}
				if ch == '\\' {
					if i+1 >= n {
						return fmt.Sprintf("ERR %d", start+1), false
					}
					esc := line[i+1]
					if esc == '"' || esc == '\\' || esc == 'n' || esc == 't' {
						i += 2
						continue
					} else {
						return fmt.Sprintf("ERR %d", i+1), false
					}
				}
				i++
			}
			if !ok {
				return fmt.Sprintf("ERR %d", start+1), false
			}
			tokens = append(tokens, "STR:" + string(line[start:i]))
		} else {
			// OP: longest match among two-char ops, then single-char ops
			var op string
			if i+1 < n {
				two := string(line[i : i+2])
				switch two {
				case "==", "!=", "<=", ">=", "&&", "||":
					op = two
				}
			}
			if op == "" {
				switch c {
				case '+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';':
					op = string(c)
				default:
					return fmt.Sprintf("ERR %d", i+1), false
				}
			}
			i += len(op)
			tokens = append(tokens, "OP:" + op)
		}
	}
	return joinTokens(tokens), true
}

func joinTokens(tokens []string) string {
	res := ""
	for k, t := range tokens {
		if k > 0 {
			res += " "
		}
		res += t
	}
	return res
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for {
		line, err := reader.ReadBytes('\n')
		if len(line) > 0 && line[len(line)-1] == '\n' {
			line = line[:len(line)-1]
		}
		if len(line) > 0 {
			// check if line is only spaces/tabs
			onlySpace := true
			for _, b := range line {
				if b != ' ' && b != '\t' {
					onlySpace = false
					break
				}
			}
			if !onlySpace {
				out, _ := tokenize(line)
				writer.WriteString(out)
				writer.WriteByte('\n')
			}
		}
		if err != nil {
			break
		}
	}
}
