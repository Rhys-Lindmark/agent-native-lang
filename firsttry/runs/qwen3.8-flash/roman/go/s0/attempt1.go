package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

var romanValues = []struct {
	value  int
	symbol string
}{
	{1000, "M"},
	{900, "CM"},
	{500, "D"},
	{400, "CD"},
	{100, "C"},
	{90, "XC"},
	{50, "L"},
	{40, "XL"},
	{10, "X"},
	{9, "IX"},
	{5, "V"},
	{4, "IV"},
	{1, "I"},
}

func toRoman(n int) string {
	var sb strings.Builder
	for _, rv := range romanValues {
		for n >= rv.value {
			sb.WriteString(rv.symbol)
			n -= rv.value
		}
	}
	return sb.String()
}

func fromRoman(s string) (int, bool) {
	if s == "" {
		return 0, false
	}
	total := 0
	i := 0
	for i < len(s) {
		matched := false
		for _, rv := range romanValues {
			if strings.HasPrefix(s[i:], rv.symbol) {
				total += rv.value
				i += len(rv.symbol)
				matched = true
				break
			}
		}
		if !matched {
			return 0, false
		}
	}
	if total < 1 || total > 3999 {
		return 0, false
	}
	if toRoman(total) != s {
		return 0, false
	}
	return total, true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		trimmed := strings.TrimSpace(line)
		if trimmed == "" {
			continue
		}
		fields := strings.Fields(trimmed)
		if len(fields) < 2 {
			fmt.Println("ERR")
			continue
		}
		cmd := fields[0]
		switch cmd {
		case "toroman":
			if len(fields) != 2 {
				fmt.Println("ERR")
				continue
			}
			numStr := fields[1]
			if numStr == "" {
				fmt.Println("ERR")
				continue
			}
			// Check for leading zeros or sign
			if numStr[0] == '0' && len(numStr) > 1 {
				fmt.Println("ERR")
				continue
			}
			if numStr[0] == '+' || numStr[0] == '-' {
				fmt.Println("ERR")
				continue
			}
			n, err := strconv.Atoi(numStr)
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			if n < 1 || n > 3999 {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(toRoman(n))
		case "fromroman":
			if len(fields) != 2 {
				fmt.Println("ERR")
				continue
			}
			val, ok := fromRoman(fields[1])
			if !ok {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(val)
		case "add":
			if len(fields) != 3 {
				fmt.Println("ERR")
				continue
			}
			v1, ok1 := fromRoman(fields[1])
			v2, ok2 := fromRoman(fields[2])
			if !ok1 || !ok2 {
				fmt.Println("ERR")
				continue
			}
			sum := v1 + v2
			if sum < 1 || sum > 3999 {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(toRoman(sum))
		default:
			fmt.Println("ERR")
		}
	}
	os.Exit(0)
}
