package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

var vals = []int{1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1}
var syms = []string{"M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"}

func toRoman(n int) string {
	if n < 1 || n > 3999 {
		return ""
	}
	var b strings.Builder
	for i, v := range vals {
		for n >= v {
			b.WriteString(syms[i])
			n -= v
		}
	}
	return b.String()
}

func fromRoman(s string) (int, bool) {
	if s == "" {
		return 0, false
	}
	// validate characters
	for _, c := range s {
		if c != 'I' && c != 'V' && c != 'X' && c != 'L' && c != 'C' && c != 'D' && c != 'M' {
			return 0, false
		}
	}
	// parse
	total := 0
	i := 0
	for i < len(s) {
		matched := false
		for j, sym := range syms {
			if strings.HasPrefix(s[i:], sym) {
				total += vals[j]
				i += len(sym)
				matched = true
				break
			}
		}
		if !matched {
			return 0, false
		}
	}
	// canonical check
	if total < 1 || total > 3999 {
		return 0, false
	}
	if toRoman(total) != s {
		return 0, false
	}
	return total, true
}

func isValidDecimal(s string) (int, bool) {
	if s == "" {
		return 0, false
	}
	if s[0] == '0' {
		return 0, false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return 0, false
		}
	}
	n, err := strconv.Atoi(s)
	if err != nil {
		return 0, false
	}
	return n, true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		fields := strings.Fields(line)
		if len(fields) == 0 {
			continue
		}
		cmd := fields[0]
		switch cmd {
		case "toroman":
			if len(fields) != 2 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			n, ok := isValidDecimal(fields[1])
			if !ok || n < 1 || n > 3999 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			fmt.Fprintln(out, toRoman(n))
		case "fromroman":
			if len(fields) != 2 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			v, ok := fromRoman(fields[1])
			if !ok {
				fmt.Fprintln(out, "ERR")
				continue
			}
			fmt.Fprintln(out, v)
		case "add":
			if len(fields) != 3 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			a, ok1 := fromRoman(fields[1])
			b, ok2 := fromRoman(fields[2])
			if !ok1 || !ok2 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			sum := a + b
			if sum < 1 || sum > 3999 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			fmt.Fprintln(out, toRoman(sum))
		default:
			fmt.Fprintln(out, "ERR")
		}
	}
}
