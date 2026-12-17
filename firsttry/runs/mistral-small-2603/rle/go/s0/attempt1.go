package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
	"unicode"
)

func encode(s string) string {
	if len(s) == 0 {
		return ""
	}
	var b strings.Builder
	count := 1
	for i := 1; i < len(s); i++ {
		if s[i] == s[i-1] {
			count++
		} else {
			b.WriteString(strconv.Itoa(count))
			b.WriteByte(s[i-1])
			count = 1
		}
	}
	b.WriteString(strconv.Itoa(count))
	b.WriteByte(s[len(s)-1])
	return b.String()
}

func isDigit(r rune) bool {
	return r >= '0' && r <= '9'
}

func decode(s string) (string, bool) {
	var b strings.Builder
	i := 0
	for i < len(s) {
		// Read count
		if i >= len(s) || !isDigit(rune(s[i])) {
			return "", false
		}
		j := i
		for j < len(s) && isDigit(rune(s[j])) {
			j++
		}
		if j == i {
			return "", false // no digits
		}
		countStr := s[i:j]
		if len(countStr) > 1 && countStr[0] == '0' {
			return "", false // leading zero not allowed
		}
		count, err := strconv.Atoi(countStr)
		if err != nil || count < 1 {
			return "", false
		}
		i = j

		// Read char
		if i >= len(s) || !unicode.IsLetter(rune(s[i])) {
			return "", false
		}
		char := s[i]
		b.WriteString(strings.Repeat(string(char), count))
		i++
	}
	return b.String(), true
}

func processLine(line string) string {
	if line == "" {
		return ""
	}
	parts := strings.SplitN(line, " ", 2)
	if len(parts) < 2 {
		return ""
	}
	command := parts[0]
	s := parts[1]

	switch command {
	case "E":
		return encode(s)
	case "D":
		decoded, ok := decode(s)
		if !ok {
			return "ERR"
		}
		return decoded
	default:
		return ""
	}
}

func main() {
	in := bufio.NewReader(os.Stdin)
	for {
		line, err := in.ReadString('\n')
		if err != nil {
			if err == io.EOF {
				break
			}
			continue
		}
		line = strings.TrimRight(line, "\n")
		result := processLine(line)
		fmt.Println(result)
	}
}
