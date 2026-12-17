package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

var romanValues = []struct {
	val int
	sym string
}{
	{1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
	{100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
	{10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"},
}

func toRoman(n int) (string, bool) {
	if n < 1 || n > 3999 {
		return "", false
	}
	var sb strings.Builder
	for _, rv := range romanValues {
		for n >= rv.val {
			sb.WriteString(rv.sym)
			n -= rv.val
		}
	}
	return sb.String(), true
}

func fromRoman(s string) (int, bool) {
	if s == "" {
		return 0, false
	}
	valMap := map[byte]int{'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
	total := 0
	lastVal := 0
	for i := len(s) - 1; i >= 0; i-- {
		char := s[i]
		v, ok := valMap[char]
		if !ok {
			return 0, false
		}
		if v < lastVal {
			total -= v
		} else {
			total += v
		}
		lastVal = v
	}

	// Canonical check: convert back to roman and compare
	if total < 1 || total > 3999 {
		return 0, false
	}
	canonical, _ := toRoman(total)
	if canonical != s {
		return 0, false
	}
	return total, true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Fields(line)
		if len(parts) == 0 {
			continue
		}

		cmd := parts[0]
		switch cmd {
		case "toroman":
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			// Validate no sign and no leading zero (unless it is just "0")
			arg := parts[1]
			if len(arg) > 0 && (arg[0] == '-' || arg[0] == '+') {
				fmt.Println("ERR")
				continue
			}
			if len(arg) > 1 && arg[0] == '0' {
				fmt.Println("ERR")
				continue
			}
			n, err := strconv.Atoi(arg)
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			res, ok := toRoman(n)
			if !ok {
				fmt.Println("ERR")
			} else {
				fmt.Println(res)
			}

		case "fromroman":
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			val, ok := fromRoman(parts[1])
			if !ok {
				fmt.Println("ERR")
			} else {
				fmt.Println(val)
			}

		case "add":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			v1, ok1 := fromRoman(parts[1])
			v2, ok2 := fromRoman(parts[2])
			if !ok1 || !ok2 {
				fmt.Println("ERR")
				continue
			}
			res, ok := toRoman(v1 + v2)
			if !ok {
				fmt.Println("ERR")
			} else {
				fmt.Println(res)
			}

		default:
			fmt.Println("ERR")
		}
	}
}
