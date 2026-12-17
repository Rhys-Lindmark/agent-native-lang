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

func isIdentCont(c byte) bool {
	return isLetter(c) || isDigit(c) || c == '_'
}

func tokenize(line string) string {
	n := len(line)
	var out []byte
	first := true
	emit := func(s string) {
		if !first {
			out = append(out, ' ')
		}
		first = false
		out = append(out, s...)
	}
	emitErr := func(col int) string {
		return fmt.Sprintf("ERR %d", col)
	}

	i := 0
	for i < n {
		c := line[i]
		if c == ' ' || c == '\t' {
			i++
			continue
		}
		col := i + 1
		if isIdentStart(c) {
			j := i + 1
			for j < n && isIdentCont(line[j]) {
				j++
			}
			emit("ID:" + line[i:j])
			i = j
			continue
		}
		if isDigit(c) {
			j := i
			for j < n && isDigit(line[j]) {
				j++
			}
			if j < n && isIdentStart(line[j]) {
				return emitErr(col)
			}
			emit("INT:" + line[i:j])
			i = j
			continue
		}
		if c == '"' {
			j := i + 1
			bad := false
			badCol := 0
			for j < n {
				ch := line[j]
				if ch == '"' {
					j++
					break
				}
				if ch == '\\' {
					if j+1 >= n {
						bad = true
						badCol = j + 1
						break
					}
					e := line[j+1]
					if e == '"' || e == '\\' || e == 'n' || e == 't' {
						j += 2
						continue
					}
					bad = true
					badCol = j + 1
					break
				}
				j++
			}
			if bad {
				return emitErr(badCol)
			}
			if j > n || line[j-1] != '"' {
				return emitErr(col)
			}
			emit("STR:" + line[i:j])
			i = j
			continue
		}
		// Operators
		if i+1 < n {
			two := line[i : i+2]
			if two == "==" || two == "!=" || two == "<=" || two == ">=" || two == "&&" || two == "||" {
				emit("OP:" + two)
				i += 2
				continue
			}
		}
		switch c {
		case '+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';':
			emit("OP:" + string(c))
			i++
			continue
		}
		return emitErr(col)
	}
	return string(out)
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()
	for scanner.Scan() {
		line := scanner.Text()
		empty := true
		for k := 0; k < len(line); k++ {
			if line[k] != ' ' && line[k] != '\t' {
				empty = false
				break
			}
		}
		if empty {
			continue
		}
		fmt.Fprintln(writer, tokenize(line))
	}
}
