package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
	"unicode"
)

func encode(s string) string {
	if s == "" {
		return ""
	}
	var result strings.Builder
	runes := []rune(s)
	count := 1
	for i := 1; i <= len(runes); i++ {
		if i < len(runes) && runes[i] == runes[i-1] {
			count++
		} else {
			result.WriteString(strconv.Itoa(count))
			result.WriteRune(runes[i-1])
			count = 1
		}
	}
	return result.String()
}

func decode(s string) (string, bool) {
	if s == "" {
		return "", true
	}
	var result strings.Builder
	i := 0
	for i < len(s) {
		// Count must be a decimal integer >= 1 with no leading zeros
		if !unicode.IsDigit(rune(s[i])) {
			return "", false
		}
		if s[i] == '0' {
			return "", false
		}

		start := i
		for i < len(s) && unicode.IsDigit(rune(s[i])) {
			i++
		}
		
		countStr := s[start:i]
		count, err := strconv.Atoi(countStr)
		if err != nil {
			return "", false
		}

		// Must be followed by a letter
		if i >= len(s) {
			return "", false
		}
		char := s[i]
		if !((char >= 'A' && char <= 'Z') || (char >= 'a' && char <= 'z')) {
			return "", false
		}
		
		for j := 0; j < count; j++ {
			result.WriteByte(char)
		}
		i++
	}
	return result.String(), true
}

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
		if len(line) > 2 {
			payload = line[2:]
		} else if len(line) == 2 {
			payload = ""
		} else {
			// Line is just "E" or "D" without space/payload
			// Based on task "command letter, one space, then the rest", 
			// we treat lines without the space as invalid or empty payload.
			// However, the spec says "E <s>", implying a space is expected.
			continue 
		}

		// Strict check for the space separator
		if line[1] != ' ' {
			continue
		}

		switch cmd {
		case 'E':
			fmt.Println(encode(payload))
		case 'D':
			res, ok := decode(payload)
			if !ok {
				fmt.Println("ERR")
			} else {
				fmt.Println(res)
			}
		}
	}
}
