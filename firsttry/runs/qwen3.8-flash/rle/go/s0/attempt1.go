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
	result := make([]byte, 0, len(s)*2)
	i := 0
	for i < len(s) {
		j := i + 1
		for j < len(s) && s[j] == s[i] {
			j++
		}
		count := j - i
		result = append(result, strconv.Itoa(count)...)
		result = append(result, s[i])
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
	for i < len(s) {
		// Parse count: one or more digits, no leading zeros (unless single digit)
		start := i
		for i < len(s) && s[i] >= '0' && s[i] <= '9' {
			i++
		}
		if i == start {
			return "", false // No digits found for count
		}
		digits := s[start:i]
		// Check for leading zeros: if length > 1 and first char is '0', invalid
		if len(digits) > 1 && digits[0] == '0' {
			return "", false
		}
		count, err := strconv.Atoi(digits)
		if err != nil || count < 1 {
			return "", false
		}
		// Now expect a letter
		if i >= len(s) {
			return "", false
		}
		ch := s[i]
		if !((ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z')) {
			return "", false
		}
		i++
		// Append the character 'count' times
		for k := 0; k < count; k++ {
			result = append(result, ch)
		}
	}
	return string(result), true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		if len(line) == 0 {
			continue
		}
		if line[0] == 'E' && len(line) >= 2 && line[1] == ' ' {
			s := line[2:]
			out := encode(s)
			fmt.Fprintln(writer, out)
		} else if line[0] == 'D' && len(line) >= 2 && line[1] == ' ' {
			s := line[2:]
			out, ok := decode(s)
			if !ok {
				fmt.Fprintln(writer, "ERR")
			} else {
				fmt.Fprintln(writer, out)
			}
		} else {
			// Invalid command format, but per spec we only handle E and D commands.
			// If the line doesn't match expected format, we could treat as error or skip.
			// The problem says each input line is "E <s>" or "D <s>", so we assume valid format.
			// But to be safe, output ERR for malformed lines? The spec doesn't say.
			// Let's just skip or print nothing. Actually, let's print ERR for safety.
			fmt.Fprintln(writer, "ERR")
		}
	}
}
