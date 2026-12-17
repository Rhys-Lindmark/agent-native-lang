package main

import (
	"bufio"
	"fmt"
	"os"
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
	if total < 1 || total > 3999 {
		return 0, false
	}
	if toRoman(total) != s {
		return 0, false
	}
	return total, true
}

func isDecimal(s string) bool {
	if s == "" {
		return false
	}
	if len(s) > 1 && s[0] == '0' {
		return false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return false
		}
	}
	return true
}

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1024*1024), 1024*1024)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()

	for sc.Scan() {
		line := sc.Text()
		if strings.TrimSpace(line) == "" {
			continue
		}
		parts := strings.Split(line, " ")
		// Tokens separated by single spaces; reject if any empty tokens or unusual spacing
		valid := true
		for _, p := range parts {
			if p == "" {
				valid = false
				break
			}
		}
		if !valid || len(parts) == 0 {
			fmt.Fprintln(w, "ERR")
			continue
		}

		switch parts[0] {
		case "toroman":
			if len(parts) != 2 || !isDecimal(parts[1]) {
				fmt.Fprintln(w, "ERR")
				continue
			}
			var n int
			fmt.Sscanf(parts[1], "%d", &n)
			r := toRoman(n)
			if r == "" {
				fmt.Fprintln(w, "ERR")
			} else {
				fmt.Fprintln(w, r)
			}
		case "fromroman":
			if len(parts) != 2 {
				fmt.Fprintln(w, "ERR")
				continue
			}
			v, ok := fromRoman(parts[1])
			if !ok {
				fmt.Fprintln(w, "ERR")
			} else {
				fmt.Fprintln(w, v)
			}
		case "add":
			if len(parts) != 3 {
				fmt.Fprintln(w, "ERR")
				continue
			}
			a, ok1 := fromRoman(parts[1])
			b, ok2 := fromRoman(parts[2])
			if !ok1 || !ok2 {
				fmt.Fprintln(w, "ERR")
				continue
			}
			sum := a + b
			r := toRoman(sum)
			if r == "" {
				fmt.Fprintln(w, "ERR")
			} else {
				fmt.Fprintln(w, r)
			}
		default:
			fmt.Fprintln(w, "ERR")
		}
	}
}
