package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// digitVal returns the numeric value of a character in base up to 36.
// It returns -1 if the character is not a valid digit.
func digitVal(c byte) int {
	if c >= '0' && c <= '9' {
		return int(c - '0')
	}
	if c >= 'a' && c <= 'z' {
		return int(c-'a') + 10
	}
	if c >= 'A' && c <= 'Z' {
		return int(c-'A') + 10
	}
	return -1
}

// parseBase parses a string as a decimal integer from 2 to 36 with no leading zeros or sign.
// Returns the base and true if valid, otherwise false.
func parseBase(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	// Check for leading zeros: "0" is not allowed since bases are 2-36, but also check format
	// The spec says: written without sign or leading zeros. So "02" is invalid, "0" is invalid (not in 2-36).
	// First char must be '1'-'9' (since min base is 2, so first digit can't be 0 unless the number is just "0" which is invalid anyway).
	if s[0] < '1' || s[0] > '9' {
		return 0, false
	}
	for i := 1; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return 0, false
		}
	}
	n, err := strconv.Atoi(s)
	if err != nil {
		return 0, false
	}
	if n < 2 || n > 36 {
		return 0, false
	}
	return n, true
}

// convert converts D from base F to base T.
// Returns the result string and an error code:
// 0 = success, 1 = ERR (invalid digit), 2 = OVERFLOW
func convert(dStr string, f, t int) (string, int) {
	var val uint64
	const maxUint64 = ^uint64(0) // 2^64 - 1

	for i := 0; i < len(dStr); i++ {
		dv := digitVal(dStr[i])
		if dv < 0 || dv >= f {
			return "", 1 // ERR
		}
		// Check overflow before multiplication: val * f + dv > maxUint64?
		// If val > maxUint64 / f, then val*f will overflow.
		if val > maxUint64/uint64(f) {
			return "", 2 // OVERFLOW
		}
		val *= uint64(f)
		// Now check if val + dv overflows
		if val > maxUint64-uint64(dv) {
			return "", 2 // OVERFLOW
		}
		val += uint64(dv)
	}

	// Convert val to base t
	if val == 0 {
		return "0", 0
	}

	var digits []byte
	for val > 0 {
		rem := val % uint64(t)
		val /= uint64(t)
		if rem < 10 {
			digits = append(digits, byte('0'+rem))
		} else {
			digits = append(digits, byte('a'+rem-10))
		}
	}

	// Reverse digits
	for i, j := 0, len(digits)-1; i < j; i, j = i+1, j-1 {
		digits[i], digits[j] = digits[j], digits[i]
	}

	return string(digits), 0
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
		line = strings.TrimRight(line, "\r\n")
		if line == "" {
			continue
		}

		parts := strings.Split(line, " ")
		if len(parts) != 3 {
			fmt.Fprintln(writer, "ERR")
			continue
		}

		fStr, tStr, dStr := parts[0], parts[1], parts[2]

		f, ok := parseBase(fStr)
		if !ok {
			fmt.Fprintln(writer, "ERR")
			continue
		}
		t, ok := parseBase(tStr)
		if !ok {
			fmt.Fprintln(writer, "ERR")
			continue
		}

		if dStr == "" {
			fmt.Fprintln(writer, "ERR")
			continue
		}

		result, status := convert(dStr, f, t)
		switch status {
		case 0:
			fmt.Fprintln(writer, result)
		case 1:
			fmt.Fprintln(writer, "ERR")
		case 2:
			fmt.Fprintln(writer, "OVERFLOW")
		default:
			fmt.Fprintln(writer, "ERR")
		}
	}
}
