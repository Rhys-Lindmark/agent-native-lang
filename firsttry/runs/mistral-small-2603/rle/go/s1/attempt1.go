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

func runLengthEncode(s string) string {
	if s == "" {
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

func runLengthDecode(s string) (string, bool) {
	var b strings.Builder
	i := 0
	for i < len(s) {
		// Read count
		start := i
		for i < len(s) && unicode.IsDigit(rune(s[i])) {
			i++
		}
		if i == start {
			return "", false // no count at start
		}
		countStr := s[start:i]
		count, err := strconv.Atoi(countStr)
		if err != nil || count < 1 {
			return "", false
		}
		if i >= len(s) {
			return "", false // count at end with no letter
		}
		letter := s[i]
		i++
		for j := 0; j < count; j++ {
			b.WriteByte(letter)
		}
	}
	return b.String(), true
}

func processLine(line string) string {
	if line == "" {
		return ""
	}
	parts := strings.SplitN(line, " ", 2)
	if len(parts) != 2 {
		return "ERR"
	}
	cmd, s := parts[0], parts[1]
	switch cmd {
	case "E":
		return runLengthEncode(s)
	case "D":
		decoded, ok := runLengthDecode(s)
		if !ok {
			return "ERR"
		}
		return decoded
	default:
		return "ERR"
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
		line = strings.TrimSuffix(line, "\n")
		if line == "" {
			continue
		}
		out := processLine(line)
		fmt.Println(out)
	}
}
