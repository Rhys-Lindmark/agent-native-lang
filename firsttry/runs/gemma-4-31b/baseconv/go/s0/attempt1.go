package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}

		parts := strings.Fields(line)
		if len(parts) != 3 {
			fmt.Println("ERR")
			continue
		}

		fStr, tStr, dStr := parts[0], parts[1], parts[2]

		// Validate F and T: decimal integer 2-36, no sign, no leading zeros
		f, fErr := validateBase(fStr)
		t, tErr := validateBase(tStr)
		if fErr != nil || tErr != nil {
			fmt.Println("ERR")
			continue
		}

		// Convert D from base F to uint64
		val, overflow, dErr := parseBase(dStr, f)
		if dErr != nil {
			fmt.Println("ERR")
			continue
		}
		if overflow {
			fmt.Println("OVERFLOW")
			continue
		}

		// Convert uint64 to base T
		fmt.Println(formatBase(val, t))
	}
}

func validateBase(s string) (int, error) {
	if s == "" {
		return 0, fmt.Errorf("empty")
	}
	// No sign allowed
	if s[0] == '+' || s[0] == '-' {
		return 0, fmt.Errorf("sign")
	}
	// No leading zeros
	if len(s) > 1 && s[0] == '0' {
		return 0, fmt.Errorf("leading zero")
	}
	if len(s) == 1 && s[0] == '0' {
		return 0, fmt.Errorf("zero")
	}

	val, err := strconv.Atoi(s)
	if err != nil || val < 2 || val > 36 {
		return 0, fmt.Errorf("range")
	}
	return val, nil
}

func parseBase(d string, base int) (uint64, bool, error) {
	var result uint64
	var overflow bool

	for i := 0; i < len(d); i++ {
		digit := charToVal(d[i])
		if digit < 0 || digit >= base {
			return 0, false, fmt.Errorf("invalid digit")
		}

		// Check for overflow: result * base + digit >= 2^64
		// result * base > (2^64 - 1) - digit
		// Since digit is at most 35, we check if result > (max - digit) / base
		const maxUint64 = ^uint64(0)
		if result > 0 {
			if result > (maxUint64-uint64(digit))/uint64(base) {
				overflow = true
			}
		}
		result = result*uint64(base) + uint64(digit)
	}
	return result, overflow, nil
}

func charToVal(c byte) int {
	if c >= '0' && c <= '9' {
		return int(c - '0')
	}
	if c >= 'a' && c <= 'z' {
		return int(c - 'a' + 10)
	}
	if c >= 'A' && c <= 'Z' {
		return int(c - 'A' + 10)
	}
	return -1
}

func formatBase(val uint64, base int) string {
	if val == 0 {
		return "0"
	}
	var res []byte
	digits := "0123456789abcdefghijklmnopqrstuvwxyz"
	for val > 0 {
		res = append(res, digits[val%uint64(base)])
		val /= uint64(base)
	}
	// Reverse slice
	for i, j := 0, len(res)-1; i < j; i, j = i+1, j-1 {
		res[i], res[j] = res[j], res[i]
	}
	return string(res)
}
