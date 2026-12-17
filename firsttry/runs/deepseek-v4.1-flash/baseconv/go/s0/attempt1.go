package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func parseBase(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	if s[0] == '0' {
		return 0, false
	}
	if s[0] == '+' || s[0] == '-' {
		return 0, false
	}
	v := 0
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c < '0' || c > '9' {
			return 0, false
		}
		v = v*10 + int(c-'0')
		if v > 36 {
			return 0, false
		}
	}
	if v < 2 || v > 36 {
		return 0, false
	}
	return v, true
}

func digitVal(c byte) int {
	switch {
	case c >= '0' && c <= '9':
		return int(c - '0')
	case c >= 'a' && c <= 'z':
		return int(c-'a') + 10
	case c >= 'A' && c <= 'Z':
		return int(c-'A') + 10
	}
	return -1
}

const maxUint64 = ^uint64(0)

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	scanner := bufio.NewScanner(reader)
	scanner.Buffer(make([]byte, 0, 1024*1024), 1024*1024)

	for scanner.Scan() {
		line := scanner.Text()
		fields := strings.Split(line, " ")
		if len(fields) != 3 {
			fmt.Fprintln(writer, "ERR")
			continue
		}
		f, okF := parseBase(fields[0])
		t, okT := parseBase(fields[1])
		if !okF || !okT {
			fmt.Fprintln(writer, "ERR")
			continue
		}
		d := fields[2]
		if len(d) == 0 {
			fmt.Fprintln(writer, "ERR")
			continue
		}

		var value uint64
		overflow := false
		valid := true

		for i := 0; i < len(d); i++ {
			dv := digitVal(d[i])
			if dv < 0 || dv >= f {
				valid = false
				break
			}
			if !overflow {
				// value * f + dv
				if value > (maxUint64-uint64(dv))/uint64(f) {
					overflow = true
				} else {
					value = value*uint64(f) + uint64(dv)
				}
			}
		}

		if !valid {
			fmt.Fprintln(writer, "ERR")
			continue
		}
		if overflow {
			fmt.Fprintln(writer, "OVERFLOW")
			continue
		}

		if value == 0 {
			fmt.Fprintln(writer, "0")
			continue
		}

		digits := "0123456789abcdefghijklmnopqrstuvwxyz"
		var buf []byte
		v := value
		for v > 0 {
			buf = append(buf, digits[v%uint64(t)])
			v /= uint64(t)
		}
		// reverse
		for i, j := 0, len(buf)-1; i < j; i, j = i+1, j-1 {
			buf[i], buf[j] = buf[j], buf[i]
		}
		fmt.Fprintln(writer, string(buf))
	}
}
