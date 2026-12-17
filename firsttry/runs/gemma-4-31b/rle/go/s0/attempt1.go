package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
	"unicode"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}

		if len(line) < 1 {
			continue
		}

		cmd := line[0]
		var payload string
		if len(line) > 1 && line[1] == ' ' {
			payload = line[2:]
		}

		switch cmd {
		case 'E':
			fmt.Println(encode(payload))
		case 'D':
			fmt.Println(decode(payload))
		}
	}
}

func encode(s string) string {
	if s == "" {
		return ""
	}

	var sb strings.Builder
	runes := []rune(s)
	count := 1

	for i := 1; i < len(runes); i++ {
		if runes[i] == runes[i-1] {
			count++
		} else {
			sb.WriteString(strconv.Itoa(count))
			sb.WriteRune(runes[i-1])
			count = 1
		}
	}
	sb.WriteString(strconv.Itoa(count))
	sb.WriteRune(runes[len(runes)-1])

	return sb.String()
}

func decode(s string) string {
	if s == "" {
		return ""
	}

	var sb strings.Builder
	i := 0
	for i < len(s) {
		// 1. Read the count (digits)
		start := i
		for i < len(s) && unicode.IsDigit(rune(s[i])) {
			i++
		}

		// Validate count: must have at least one digit, no leading zeros (unless just '0' but task says count >= 1)
		numStr := s[start:i]
		if numStr == "" {
			return "ERR"
		}
		if numStr[0] == '0' {
			return "ERR" // Leading zero or count is 0
		}

		count, err := strconv.Atoi(numStr)
		if err != nil || count < 1 {
			return "ERR"
		}

		// 2. Read the character
		if i >= len(s) {
			return "ERR" // Count without trailing character
		}
		char := s[i]
		if !((char >= 'a' && char <= 'z') || (char >= 'A' && char <= 'Z')) {
			return "ERR"
		}
		i++

		// Append character 'count' times
		for j := 0; j < count; j++ {
			sb.WriteByte(char)
		}
	}

	return sb.String()
}
