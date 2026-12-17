package main

import (
	"bufio"
	"fmt"
	"math/bits"
	"os"
	"strings"
)

func parseBase(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	// Must be decimal integer from 2 to 36 without sign or leading zeros.
	for _, c := range s {
		if c < '0' || c > '9' {
			return 0, false
		}
	}
	if len(s) > 1 && s[0] == '0' {
		return 0, false
	}
	n := 0
	for _, c := range s {
		d := int(c - '0')
		if n > (math.MaxInt- d)/10 {
			return 0, false
		}
		n = n*10 + d
	}
	if n < 2 || n > 36 {
		return 0, false
	}
	return n, true
}

func digitValue(c byte, base int) (int, bool) {
	var v int
	if c >= '0' && c <= '9' {
		v = int(c - '0')
	} else if c >= 'a' && c <= 'z' {
		v = int(c-'a') + 10
	} else if c >= 'A' && c <= 'Z' {
		v = int(c-'A') + 10
	} else {
		return 0, false
	}
	if v >= base {
		return 0, false
	}
	return v, true
}

func convertD(dStr string, baseF int) (uint64, bool, bool) {
	// Returns: value, overflow, invalidDigit
	if len(dStr) == 0 {
		return 0, false, true
	}
	var val uint64
	for i := 0; i < len(dStr); i++ {
		c := dStr[i]
		dv, ok := digitValue(c, baseF)
		if !ok {
			return 0, false, true
		}
		// Check for overflow: val * baseF + dv >= 2^64
		// We need to check if val > (2^64 - 1 - dv) / baseF
		// Or equivalently, if val * baseF + dv would overflow uint64
		// Since we're working with uint64, multiplication and addition wrap around.
		// We need to detect when the true mathematical value >= 2^64.
		
		// Check if val * baseF would overflow or exceed limit
		maxValBeforeAdd := (uint64(1)<<64 - 1 - uint64(dv)) / uint64(baseF)
		if val > maxValBeforeAdd {
			return 0, true, false
		}
		val = val*uint64(baseF) + uint64(dv)
	}
	return val, false, false
}

func formatBase(val uint64, baseT int) string {
	if val == 0 {
		return "0"
	}
	var digits []byte
	for val > 0 {
		d := val % uint64(baseT)
		var c byte
		if d < 10 {
			c = byte('0' + d)
		} else {
			c = byte('a' + d - 10)
		}
		digits = append(digits, c)
		val /= uint64(baseT)
	}
	// Reverse
	for i, j := 0, len(digits)-1; i < j; i, j = i+1, j-1 {
		digits[i], digits[j] = digits[j], digits[i]
	}
	return string(digits)
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		tokens := strings.Split(line, " ")
		if len(tokens) != 3 {
			fmt.Fprintln(writer, "ERR")
			continue
		}
		fStr, tStr, dStr := tokens[0], tokens[1], tokens[2]

		baseF, ok := parseBase(fStr)
		if !ok {
			fmt.Fprintln(writer, "ERR")
			continue
		}
		baseT, ok := parseBase(tStr)
		if !ok {
			fmt.Fprintln(writer, "ERR")
			continue
		}

		val, overflow, invalid := convertD(dStr, baseF)
		if invalid {
			fmt.Fprintln(writer, "ERR")
			continue
		}
		if overflow {
			fmt.Fprintln(writer, "OVERFLOW")
			continue
		}
		result := formatBase(val, baseT)
		fmt.Fprintln(writer, result)
	}
}
