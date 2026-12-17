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

		tokens := strings.Fields(line)
		if len(tokens) != 3 {
			fmt.Println("ERR")
			continue
		}

		fStr, tStr, dStr := tokens[0], tokens[1], tokens[2]

		// Validate F and T
		f, fErr := parseBase(fStr)
		t, tErr := parseBase(tStr)
		if fErr != nil || tErr != nil {
			fmt.Println("ERR")
			continue
		}

		// Convert D from base F to decimal (uint64)
		val, err := parseValue(dStr, f)
		if err != nil {
			if err.Error() == "OVERFLOW" {
				fmt.Println("OVERFLOW")
			} else {
				fmt.Println("ERR")
			}
			continue
		}

		// Convert decimal to base T
		fmt.Println(formatValue(val, t))
	}
}

func parseBase(s string) (int, error) {
	if s == "" {
		return 0, fmt.Errorf("err")
	}
	// No leading zeros unless the number is just "0"
	if len(s) > 1 && s[0] == '0' {
		return 0, fmt.Errorf("err")
	}
	// No sign
	if s[0] == '-' || s[0] == '+' {
		return 0, fmt.Errorf("err")
	}

	val, err := strconv.Atoi(s)
	if err != nil || val < 2 || val > 36 {
		return 0, fmt.Errorf("err")
	}
	return val, nil
}

func parseValue(s string, base int) (uint64, error) {
	var result uint64 = 0
	const maxUint64 = ^uint64(0)

	for i := 0; i < len(s); i++ {
		digit := charToVal(s[i])
		if digit < 0 || digit >= base {
			return 0, fmt.Errorf("ERR")
		}

		// Check for overflow: result * base + digit >= 2^64
		// result * base > maxUint64 - digit
		if result > 0 {
			if result > (maxUint64-uint64(digit))/uint64(base) {
				return 0, fmt.Errorf("OVERFLOW")
			}
		}
		result = result*uint64(base) + uint64(digit)
	}
	return result, nil
}

func formatValue(val uint64, base int) string {
	if val == 0 {
		return "0"
	}
	const charset = "0123456789abcdefghijklmnopqrstuvwxyz"
	var res []byte
	for val > 0 {
		res = append(res, charset[val%uint64(base)])
		val /= uint64(base)
	}
	// Reverse slice
	for i, j := 0, len(res)-1; i < j; i, j = i+1, j-1 {
		res[i], res[j] = res[j], res[i]
	}
	return string(res)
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
