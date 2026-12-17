package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
)

func encode(s string) string {
	if len(s) == 0 {
		return ""
	}
	var result []byte
	i := 0
	for i < len(s) {
		char := s[i]
		count := 1
		j := i + 1
		for j < len(s) && s[j] == char {
			count++
			j++
		}
		result = append(result, []byte(strconv.Itoa(count))...)
		result = append(result, char)
		i = j
	}
	return string(result)
}

func decode(s string) (string, bool) {
	if len(s) == 0 {
		return "", true
	}
	var result []byte
	i := 0
	n := len(s)
	for i < n {
		// Parse count: decimal integer >= 1 with no leading zeros
		start := i
		// Must start with a digit
		if s[i] < '0' || s[i] > '9' {
			return "", false
		}
		// No leading zeros unless it's just "0", but 0 is invalid anyway since count >= 1
		if s[i] == '0' {
			return "", false
		}
		for i < n && s[i] >= '0' && s[i] <= '9' {
			i++
		}
		countStr := s[start:i]
		count, err := strconv.Atoi(countStr)
		if err != nil || count < 1 {
			return "", false
		}
		// Next character must be a letter
		if i >= n {
			return "", false
		}
		ch := s[i]
		if !isLetter(ch) {
			return "", false
		}
		i++
		for k := 0; k < count; k++ {
			result = append(result, ch)
		}
	}
	return string(result), true
}

func isLetter(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			break
		}
		// Remove trailing newline/carriage return
		if len(line) > 0 && line[len(line)-1] == '\n' {
			line = line[:len(line)-1]
		}
		if len(line) > 0 && line[len(line)-1] == '\r' {
			line = line[:len(line)-1]
		}
		// Skip completely empty lines
		if len(line) == 0 {
			continue
		}
		// Line format: "<cmd> <rest>" where cmd is E or D, rest may be empty
		if len(line) < 2 {
			// Invalid format? The spec says each input line is `E <s>` or `D <s>`.
			// If the line doesn't match, we might need to handle it. But let's assume valid format.
			// Actually, if line is just "E" or "D" without space, that's not matching the pattern.
			// Let's check: must have at least command and space.
			// If line[0] is E or D and line[1] is space, proceed. Otherwise skip or error?
			// The problem says "Each input line is `E <s>` or `D <s>`". So we can assume well-formed except for edge cases.
			// For safety, if it doesn't match, skip.
			continue
		}
		cmd := line[0]
		if line[1] != ' ' {
			continue
		}
		s := line[2:]
		switch cmd {
		case 'E':
			out := encode(s)
			fmt.Fprintln(writer, out)
		case 'D':
			out, ok := decode(s)
			if !ok {
				fmt.Fprintln(writer, "ERR")
			} else {
				fmt.Fprintln(writer, out)
			}
		default:
			// Unknown command, skip
			continue
		}
	}
}
