package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func parseBase(s string) (uint64, bool) {
	if len(s) == 0 {
		return 0, false
	}
	if len(s) > 1 && s[0] == '0' {
		return 0, false
	}
	var v uint64
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c < '0' || c > '9' {
			return 0, false
		}
		v = v*10 + uint64(c-'0')
		if v > 36 {
			return 0, false
		}
	}
	if v < 2 {
		return 0, false
	}
	return v, true
}

func digitVal(c byte) (uint64, bool) {
	switch {
	case c >= '0' && c <= '9':
		return uint64(c - '0'), true
	case c >= 'a' && c <= 'z':
		return uint64(c-'a') + 10, true
	case c >= 'A' && c <= 'Z':
		return uint64(c-'A') + 10, true
	}
	return 0, false
}

const limit = uint64(1) << 63 // we'll detect overflow via 2^64 threshold

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	const maxVal = ^uint64(0) // 2^64 - 1

	for {
		line, err := reader.ReadString('\n')
		if len(line) == 0 && err != nil {
			break
		}
		line = strings.TrimRight(line, "\n")
		line = strings.TrimRight(line, "\r")
		tokens := strings.Split(line, " ")
		if len(tokens) != 3 {
			fmt.Fprintln(writer, "ERR")
			if err != nil {
				break
			}
			continue
		}
		fStr, tStr, dStr := tokens[0], tokens[1], tokens[2]
		fBase, okF := parseBase(fStr)
		tBase, okT := parseBase(tStr)
		if !okF || !okT {
			fmt.Fprintln(writer, "ERR")
			if err != nil {
				break
			}
			continue
		}
		// validate D
		if len(dStr) == 0 {
			fmt.Fprintln(writer, "ERR")
			if err != nil {
				break
			}
			continue
		}
		var val uint64
		overflow := false
		valid := true
		for i := 0; i < len(dStr); i++ {
			dv, ok := digitVal(dStr[i])
			if !ok || dv >= fBase {
				valid = false
				break
			}
			if !overflow {
				// check val*fBase + dv >= 2^64
				if val > (maxVal-dv)/fBase {
					overflow = true
				} else {
					val = val*fBase + dv
				}
			}
		}
		if !valid {
			fmt.Fprintln(writer, "ERR")
			if err != nil {
				break
			}
			continue
		}
		if overflow {
			fmt.Fprintln(writer, "OVERFLOW")
			if err != nil {
				break
			}
			continue
		}
		// convert val to base tBase
		if val == 0 {
			fmt.Fprintln(writer, "0")
		} else {
			var buf [64]byte
			pos := len(buf)
			for val > 0 {
				pos--
				d := val % tBase
				if d < 10 {
					buf[pos] = byte('0' + d)
				} else {
					buf[pos] = byte('a' + d - 10)
				}
				val /= tBase
			}
			writer.Write(buf[pos:])
			writer.WriteByte('\n')
		}
		if err != nil {
			break
		}
	}
}
