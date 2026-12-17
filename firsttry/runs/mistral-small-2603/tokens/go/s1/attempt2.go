package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strings"
	"unicode"
)

func main() {
	readAndTokenize(os.Stdin, os.Stdout)
}

func readAndTokenize(in io.Reader, out io.Writer) {
	scanner := bufio.NewScanner(in)
	for scanner.Scan() {
		line := scanner.Text()
		tokens, errCol := tokenizeLine(line)
		if errCol != 0 {
			fmt.Fprintf(out, "ERR %d\n", errCol)
		} else {
			for i, t := range tokens {
				if i > 0 {
					fmt.Fprint(out, " ")
				}
				fmt.Fprint(out, t)
			}
			fmt.Fprintln(out)
		}
	}
}

type token struct {
	kind string
	text string
}

func tokenizeLine(line string) ([]token, int) {
	var tokens []token
	i := 0
	for i < len(line) {
		ch := rune(line[i])
		switch {
		case unicode.IsSpace(ch):
			i++
		case isIDStart(ch):
			start := i
			i++
			for i < len(line) && (unicode.IsLetter(rune(line[i])) || unicode.IsDigit(rune(line[i])) || line[i] == '_') {
				i++
			}
			if i < len(line) && (unicode.IsLetter(rune(line[i])) || line[i] == '_') {
				return nil, start + 1
			}
			tokens = append(tokens, token{kind: "ID", text: line[start:i]})
		case unicode.IsDigit(ch):
			start := i
			i++
			for i < len(line) && unicode.IsDigit(rune(line[i])) {
				i++
			}
			if i < len(line) && (unicode.IsLetter(rune(line[i])) || line[i] == '_') {
				return nil, start + 1
			}
			tokens = append(tokens, token{kind: "INT", text: line[start:i]})
		case ch == '"':
			start := i
			i++
			var text strings.Builder
			text.WriteByte('"')
			escaped := false
			for i < len(line) {
				c := line[i]
				if escaped {
					switch c {
					case '"', '\\', 'n', 't':
						text.WriteByte('\\')
						text.WriteByte(c)
						escaped = false
						i++
					default:
						return nil, start + 1
					}
				} else {
					if c == '\\' {
						escaped = true
						i++
					} else if c == '"' {
						text.WriteByte('"')
						i++
						break
					} else {
						text.WriteByte(c)
						i++
					}
				}
			}
			if escaped || i >= len(line) {
				return nil, start + 1
			}
			tokens = append(tokens, token{kind: "STR", text: text.String()})
		case isOpStart(ch):
			start := i
			i++
			if start+1 <= len(line) {
				pair := line[start : start+2]
				switch pair {
				case "==", "!=", "<=", ">=", "&&", "||":
					tokens = append(tokens, token{kind: "OP", text: pair})
					i += 2
					continue
				}
			}
			tokens = append(tokens, token{kind: "OP", text: line[start:i]})
		default:
			return nil, i + 1
		}
	}
	return tokens, 0
}

func isIDStart(ch rune) bool {
	return ch == '_' || unicode.IsLetter(ch)
}

func isOpStart(ch rune) bool {
	switch ch {
	case '+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';', '&', '|':
		return true
	}
	return false
}
