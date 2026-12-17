package main

import (
	"bufio"
	"io"
	"os"
	"strings"
)

func isLetter(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')
}

func encode(s string) string {
	var out strings.Builder
	i := 0
	n := len(s)
	for i = 0; i < n; {
		c := s[i]
		j := i
		for j = i; j < n && s[j] == c; j++ {
		}
		out.WriteString(itoa(j - i))
		out.WriteByte(c)
		i = j
	}
	return out.String()
}

func itoa(x int) string {
	if x == 0 {
		return "0"
	}
	var b [20]byte
	pos := len(b)
	for x > 0 {
		pos--
		b[pos] = byte('0' + x%10)
		x /= 10
	}
	return string(b[pos:])
}

func decode(s string) (string, bool) {
	var out strings.Builder
	n := len(s)
	i := 0
	for i = 0; i < n; {
		if s[i] < '0' || s[i] > '9' {
			return "", false
		}
		start := i
		for i < n && s[i] >= '0' && s[i] <= '9' {
			i++
		}
		if s[start] == '0' {
			return "", false
		}
		if i >= n || !isLetter(s[i]) {
			return "", false
		}
		count := 0
		for k := start; k < i; k++ {
			count = count*10 + int(s[k]-'0')
			if count > 1<<30 {
				return "", false
			}
		}
		c := s[i]
		i++
		for k := 0; k < count; k++ {
			out.WriteByte(c)
		}
	}
	return out.String(), true
}

func main() {
	in := bufio.NewReader(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	for {
		line, err := in.ReadString('\n')
		if len(line) == 0 && err != nil {
			break
		}
		line = strings.TrimSuffix(line, "\n")
		line = strings.TrimSuffix(line, "\r")
		if line == "" {
			if err != nil {
				break
			}
			continue
		}
		if len(line) >= 2 && line[1] == ' ' {
			cmd := line[0]
			rest := line[2:]
			if cmd == 'E' {
				out.WriteString(encode(rest))
				out.WriteByte('\n')
			} else if cmd == 'D' {
				res, ok := decode(rest)
				if ok {
					out.WriteString(res)
					out.WriteByte('\n')
				} else {
					out.WriteString("ERR\n")
				}
			} else {
				out.WriteString("ERR\n")
			}
		} else {
			out.WriteString("ERR\n")
		}
		if err != nil {
			break
		}
	}
}
