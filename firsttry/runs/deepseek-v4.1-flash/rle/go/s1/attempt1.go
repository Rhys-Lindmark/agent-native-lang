package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func encode(s string) string {
	if s == "" {
		return ""
	}
	var b strings.Builder
	i := 0
	n := len(s)
	for i = 0; i < n; {
		j := i
		for j < n && s[j] == s[i] {
			j++
		}
		fmt.Fprintf(&b, "%d%c", j-i, s[i])
		i = j
	}
	return b.String()
}

func isLetter(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')
}

func decode(s string) (string, bool) {
	var b strings.Builder
	i := 0
	n := len(s)
	for i = 0; i < n; {
		start := i
		for start < n && s[start] >= '0' && s[start] <= '9' {
			start++
		}
		if start == i {
			return "", false
		}
		// no leading zeros
		if s[i] == '0' {
			return "", false
		}
		if start >= n || !isLetter(s[start]) {
			return "", false
		}
		count := 0
		for k := i; k < start; k++ {
			count = count*10 + int(s[k]-'0')
		}
		if count < 1 {
			return "", false
		}
		for c := 0; c < count; c++ {
			b.WriteByte(s[start])
		}
		i = start + 1
	}
	return b.String(), true
}

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1024*1024), 1024*1024)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	for sc.Scan() {
		line := sc.Text()
		if line == "" {
			continue
		}
		if len(line) < 2 || line[1] != ' ' {
			fmt.Fprintln(w, "ERR")
			continue
		}
		cmd := line[0]
		arg := line[2:]
		if cmd == 'E' {
			fmt.Fprintln(w, encode(arg))
		} else if cmd == 'D' {
			res, ok := decode(arg)
			if ok {
				fmt.Fprintln(w, res)
			} else {
				fmt.Fprintln(w, "ERR")
			}
		} else {
			fmt.Fprintln(w, "ERR")
		}
	}
}
