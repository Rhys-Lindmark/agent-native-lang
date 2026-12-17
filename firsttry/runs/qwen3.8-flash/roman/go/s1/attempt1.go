package main

import (
	"bufio"
	"fmt"
	"os"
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

func intToRoman(n int) string {
	if n < 1 || n > 3999 {
		return ""
	}
	var sb strings.Builder
	for _, rv := range romanValues {
		for n >= rv.value {
			sb.WriteString(rv.symbol)
			n -= rv.value
		}
	}
	return sb.String()
}

func romanToInt(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	val := 0
	i := 0
	for _, rv := range romanValues {
		for i+len(rv.symbol) <= len(s) && s[i:i+len(rv.symbol)] == rv.symbol {
			val += rv.value
			i += len(rv.symbol)
		}
	}
	if i != len(s) {
		return 0, false
	}
	if val < 1 || val > 3999 {
		return 0, false
	}
	// Verify canonical form: convert back and compare
	canonical := intToRoman(val)
	if canonical != s {
		return 0, false
	}
	return val, true
}

func isCanonicalRoman(s string) bool {
	_, ok := romanToInt(s)
	return ok
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		tokens := strings.Fields(line)
		if len(tokens) == 0 {
			fmt.Println("ERR")
			continue
		}
		cmd := tokens[0]
		switch cmd {
		case "toroman":
			if len(tokens) != 2 {
				fmt.Println("ERR")
				continue
			}
			arg := tokens[1]
			// Check it's a valid decimal integer with no sign and no leading zero
			if len(arg) == 0 {
				fmt.Println("ERR")
				continue
			}
			// Must be all digits
			for _, c := range arg {
				if c < '0' || c > '9' {
					fmt.Println("ERR")
					goto next
				}
			}
			// No leading zero unless the number is exactly "0" (but 0 is out of range anyway)
			if len(arg) > 1 && arg[0] == '0' {
				fmt.Println("ERR")
				continue
			}
			if arg == "0" {
				fmt.Println("ERR")
				continue
			}
			// Parse integer
			n := 0
			for _, c := range arg {
				d := int(c - '0')
				n = n*10 + d
				if n > 3999 {
					fmt.Println("ERR")
					goto next
				}
			}
			if n < 1 || n > 3999 {
				fmt.Println("ERR")
				continue
			}
			result := intToRoman(n)
			fmt.Println(result)
		case "fromroman":
			if len(tokens) != 2 {
				fmt.Println("ERR")
				continue
			}
			s := tokens[1]
			val, ok := romanToInt(s)
			if !ok {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(val)
		case "add":
			if len(tokens) != 3 {
				fmt.Println("ERR")
				continue
			}
			s1 := tokens[1]
			s2 := tokens[2]
			v1, ok1 := romanToInt(s1)
			v2, ok2 := romanToInt(s2)
			if !ok1 || !ok2 {
				fmt.Println("ERR")
				continue
			}
			sum := v1 + v2
			if sum < 1 || sum > 3999 {
				fmt.Println("ERR")
				continue
			}
			result := intToRoman(sum)
			fmt.Println(result)
		default:
			fmt.Println("ERR")
		}
	next:
	}
}
