package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

var romanToDecimal = map[rune]int{
	'I': 1,
	'V': 5,
	'X': 10,
	'L': 50,
	'C': 100,
	'D': 500,
	'M': 1000,
}

var decimalToRoman = []struct {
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

func toRoman(n int) (string, bool) {
	if n < 1 || n > 3999 {
		return "", false
	}
	var sb strings.Builder
	for _, entry := range decimalToRoman {
		for n >= entry.value {
			sb.WriteString(entry.symbol)
			n -= entry.value
		}
	}
	return sb.String(), true
}

func fromRoman(s string) (int, bool) {
	if s == "" {
		return 0, false
	}
	total := 0
	prev := 0
	for i := len(s) - 1; i >= 0; i-- {
		c := s[i]
		val, ok := romanToDecimal[rune(c)]
		if !ok {
			return 0, false
		}
		if val < prev {
			total -= val
		} else {
			total += val
		}
		prev = val
	}
	return total, true
}

func validRoman(s string) bool {
	if s == "" {
		return false
	}
	for _, c := range s {
		if _, ok := romanToDecimal[c]; !ok {
			return false
		}
	}
	_, valid := fromRoman(s)
	return valid
}

func processLine(line string) string {
	parts := strings.SplitN(strings.TrimSpace(line), " ", 3)
	if len(parts) == 0 {
		return "ERR"
	}
	command := parts[0]
	switch command {
	case "toroman":
		if len(parts) != 2 {
			return "ERR"
		}
		n, err := strconv.Atoi(parts[1])
		if err != nil || n < 1 || n > 3999 {
			return "ERR"
		}
		roman, ok := toRoman(n)
		if !ok {
			return "ERR"
		}
		return roman
	case "fromroman":
		if len(parts) != 2 {
			return "ERR"
		}
		s := parts[1]
		if !validRoman(s) {
			return "ERR"
		}
		val, ok := fromRoman(s)
		if !ok || val < 1 || val > 3999 {
			return "ERR"
		}
		return strconv.Itoa(val)
	case "add":
		if len(parts) != 3 {
			return "ERR"
		}
		s1, s2 := parts[1], parts[2]
		if !validRoman(s1) || !validRoman(s2) {
			return "ERR"
		}
		v1, _ := fromRoman(s1)
		v2, _ := fromRoman(s2)
		sum := v1 + v2
		if sum < 1 || sum > 3999 {
			return "ERR"
		}
		roman, ok := toRoman(sum)
		if !ok {
			return "ERR"
		}
		return roman
	default:
		return "ERR"
	}
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		result := processLine(line)
		fmt.Println(result)
	}
	if err := scanner.Err(); err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}
}
