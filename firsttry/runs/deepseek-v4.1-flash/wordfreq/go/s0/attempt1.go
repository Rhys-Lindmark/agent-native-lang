package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
)

func main() {
	in := bufio.NewReaderSize(os.Stdin, 1<<20)

	line, err := in.ReadString('\n')
	// parse k from first line (trim trailing newline/CR)
	k := 0
	{
		s := line
		for len(s) > 0 && (s[len(s)-1] == '\n' || s[len(s)-1] == '\r') {
			s = s[:len(s)-1]
		}
		// parse integer manually to be safe
		neg := false
		i := 0
		for i < len(s) && (s[i] == ' ' || s[i] == '\t') {
			i++
		}
		if i < len(s) && (s[i] == '+' || s[i] == '-') {
			neg = s[i] == '-'
			i++
		}
		val := 0
		parsed := false
		for i < len(s) && s[i] >= '0' && s[i] <= '9' {
			val = val*10 + int(s[i]-'0')
			i++
			parsed = true
		}
		if parsed {
			if neg {
				val = -val
			}
			k = val
		}
	}
	if err != nil && err != io.EOF {
		// still exit 0
	}
	if k < 0 {
		k = 0
	}

	counts := make(map[string]int)

	// process rest of stdin
	process := func(chunk []byte) {
		word := make([]byte, 0, 32)
		flush := func() {
			if len(word) > 0 {
				counts[string(word)]++
				word = word[:0]
			}
		}
		for _, c := range chunk {
			if c >= 'A' && c <= 'Z' {
				word = append(word, c+('a'-'A'))
			} else if (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') {
				word = append(word, c)
			} else {
				flush()
			}
		}
		// don't flush at chunk boundary; need to keep word state across chunks.
		// To handle this, we store leftover in a buffer.
		// Simpler: read all remaining and process at once.
		_ = word
	}

	// Simpler approach: read all remaining bytes then process.
	rest, _ := io.ReadAll(in)
	_ = process

	word := make([]byte, 0, 32)
	for _, c := range rest {
		if c >= 'A' && c <= 'Z' {
			word = append(word, c+('a'-'A'))
		} else if (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') {
			word = append(word, c)
		} else {
			if len(word) > 0 {
				counts[string(word)]++
				word = word[:0]
			}
		}
	}
	if len(word) > 0 {
		counts[string(word)]++
	}

	type wc struct {
		w string
		c int
	}
	list := make([]wc, 0, len(counts))
	for w, c := range counts {
		list = append(list, wc{w, c})
	}
	sort.Slice(list, func(i, j int) bool {
		if list[i].c != list[j].c {
			return list[i].c > list[j].c
		}
		return list[i].w < list[j].w
	})

	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	n := k
	if n > len(list) {
		n = len(list)
	}
	for i := 0; i < n; i++ {
		fmt.Fprintf(out, "%s %d\n", list[i].w, list[i].c)
	}
}
