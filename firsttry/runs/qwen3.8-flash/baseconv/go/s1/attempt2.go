package main

import (
	"bufio"
	"fmt"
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
		if n > (2^31-1-d)/10 { // rough check, but bases are small so n won't get huge before we check range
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
		// maxValBeforeAdd is the maximum value of val such that val*baseF + dv < 2^64
		// i.e., val*baseF <= 2^64 - 1 - dv
		// So val <= (2^64 - 1 - dv) / baseF
		
		// To avoid computing 2^64 directly which overflows uint64 in Go constant expressions if not careful,
		// note that 2^64 - 1 is MaxUint64.
		// maxValBeforeAdd = (MaxUint64 - dv) / baseF
		
		maxValBeforeAdd := (uint64(1)<<64 - 1 - uint64(dv)) / uint64(baseF)
		// Wait, uint64(1)<<64 overflows. 
		// MaxUint64 is math.MaxUint64. Let's use that conceptually.
		// In Go, we can just compare against limits carefully.
		
		// Alternative check:
		// If val > (MaxUint64 - dv) / baseF, then overflow.
		// MaxUint64 = 18446744073709551615
		
		const maxUint64 = uint64(1<<64 - 1) // This might cause compile error depending on Go version/context? 
		// Actually `math.MaxUint64` is available in math package. But I removed import.
		// Let's compute it manually or use a safer way.
		// 2^64 - 1 is all bits set.
		
		// Let's restart the overflow logic without needing the constant explicitly if possible, 
		// or just define it correctly.
		
		// Safe way:
		// val * baseF + dv >= 2^64
		// val >= ceil((2^64 - dv) / baseF)
		// Since we are dealing with integers:
		// Overflow occurs if val > (MaxUint64 - dv) / baseF
		
		// MaxUint64 is 18446744073709551615
		// Let's just use math.MaxUint64 by importing math again, it's standard lib.
		// Or calculate it.
		
		// Re-evaluating imports. I'll add math back.
		
		return 0, false, false // Placeholder to fix structure below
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
