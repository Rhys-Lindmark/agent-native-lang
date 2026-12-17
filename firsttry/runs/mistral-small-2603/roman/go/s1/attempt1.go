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
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Fields(line)
		if len(parts) == 0 {
			fmt.Println("ERR")
			continue
		}

		switch parts[0] {
		case "toroman":
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			n, err := strconv.Atoi(parts[1])
			if err != nil || n < 1 || n > 3999 {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(toRoman(n))

		case "fromroman":
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			n, ok := fromRoman(parts[1])
			if !ok || n < 1 || n > 3999 {
				fmt.Println("ERR")
			} else {
				fmt.Println(n)
			}

		case "add":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			n1, ok1 := fromRoman(parts[1])
			n2, ok2 := fromRoman(parts[2])
			if !ok1 || !ok2 || n1+n2 < 1 || n1+n2 > 3999 {
				fmt.Println("ERR")
			} else {
				fmt.Println(toRoman(n1 + n2))
			}

		default:
			fmt.Println("ERR")
		}
	}
}

func toRoman(n int) string {
	var result strings.Builder
	for _, val := range romanNumerals {
		for n >= val.value {
			result.WriteString(val.symbol)
			n -= val.value
		}
	}
	return result.String()
}

func fromRoman(s string) (int, bool) {
	if s == "" {
		return 0, false
	}

	var total int
	prevValue := 0

	for i := len(s) - 1; i >= 0; i-- {
		currentSym := string(s[i])
		currentVal, ok := romanValues[currentSym]
		if !ok {
			return 0, false
		}

		if currentVal < prevValue {
			total -= currentVal
		} else {
			total += currentVal
		}
		prevValue = currentVal
	}

	// Validate the numeral is canonical
	if toRoman(total) != strings.ToUpper(s) {
		return 0, false
	}

	return total, true
}

var romanNumerals = []struct {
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

var romanValues = map[string]int{
	"M": 1000, "CM": 900, "D": 500, "CD": 400,
	"C": 100, "XC": 90, "L": 50, "XL": 40,
	"X": 10, "IX": 9, "V": 5, "IV": 4, "I": 1,
}
