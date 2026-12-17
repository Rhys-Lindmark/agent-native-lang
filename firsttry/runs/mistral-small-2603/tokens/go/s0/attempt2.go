package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strings"
	"unicode"
)

type Tok struct {
	Kind string
	Text string
	Col  int
}

func tokenizeLine(line string) []Tok {
	var toks []Tok
	i := 0
	skip := func() {
		for i < len(line) && (line[i] == ' ' || line[i] == '\t') {
			i++
		}
	}
	skip()
	if i == len(line) {
		return toks
	}

	startCol := func() int { return i + 1 }

	for i < len(line) {
		ch := rune(line[i])
		switch {
		case ch == '"':
			// STR
			j := i + 1
			closed := false
			for j < len(line) {
				if line[j] == '\\' {
					j++
					if j >= len(line) {
						return []Tok{{"ERR", fmt.Sprintf("ERR %d", startCol()), startCol()}}
					}
					switch line[j] {
					case '"', '\\', 'n', 't':
						j++
					default:
						return []Tok{{"ERR", fmt.Sprintf("ERR %d", startCol()), startCol()}}
					}
				} else if line[j] == '"' {
					closed = true
					break
				} else {
					j++
				}
			}
			if !closed {
				return []Tok{{"ERR", fmt.Sprintf("ERR %d", startCol()), startCol()}}
			}
			toks = append(toks, Tok{"STR", line[i : j+1], startCol()})
			i = j + 1

		case unicode.IsLetter(ch) || ch == '_':
			// ID
			j := i + 1
			for j < len(line) && (unicode.IsLetter(rune(line[j])) || unicode.IsDigit(rune(line[j])) || line[j] == '_') {
				j++
			}
			toks = append(toks, Tok{"ID", line[i:j], startCol()})
			i = j

		case unicode.IsDigit(ch):
			// INT
			j := i + 1
			for j < len(line) && unicode.IsDigit(rune(line[j])) {
				j++
			}
			if j < len(line) && (unicode.IsLetter(rune(line[j])) || line[j] == '_') {
				return []Tok{{"ERR", fmt.Sprintf("ERR %d", startCol()), startCol()}}
			}
			toks = append(toks, Tok{"INT", line[i:j], startCol()})
			i = j

		case ch == '=' || ch == '!' || ch == '<' || ch == '>' || ch == '&' || ch == '|':
			// OP: longest match
			ops := []string{"==", "!=", "<=", ">=", "&&", "||"}
			found := ""
			for _, op := range ops {
				if strings.HasPrefix(line[i:], op) {
					if len(op) > len(found) {
						found = op
					}
				}
			}
			if found != "" {
				toks = append(toks, Tok{"OP", found, startCol()})
				i += len(found)
				continue
			}
			// single char ops
			singleOps := "+-*/<>=!(){};"
			if strings.ContainsRune(singleOps, ch) {
				toks = append(toks, Tok{"OP", string(ch), startCol()})
				i++
				continue
			}
			fallthrough

		default:
			return []Tok{{"ERR", fmt.Sprintf("ERR %d", startCol()), startCol()}}
		}

		skip()
	}
	return toks
}

func main() {
	in := bufio.NewReader(os.Stdin)
	for {
		line, err := in.ReadString('\n')
		if err != nil {
			if err == io.EOF {
				break
			}
			fmt.Fprintln(os.Stderr, "read error:", err)
			os.Exit(1)
		}
		toks := tokenizeLine(line)
		if len(toks) == 0 {
			continue
		}
		if toks[0].Kind == "ERR" {
			fmt.Println(toks[0].Text)
			continue
		}
		var out []string
		for _, t := range toks {
			out = append(out, fmt.Sprintf("%s:%s", t.Kind, t.Text))
		}
		fmt.Println(strings.Join(out, " "))
	}
}
