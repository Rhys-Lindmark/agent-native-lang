package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read the first line for k.
	kLine, err := reader.ReadString('\n')
	if err != nil && err != io.EOF {
		fmt.Println("ERR")
		return
	}

	var k int
	// Parse the first line as an integer (trim whitespace).
	// Use a simple scan to be robust to \r\n.
	trimmed := ""
	for _, r := range kLine {
		if r == '\n' || r == '\r' {
			break
		}
		trimmed += string(r)
	}
	_, perr := fmt.Sscanf(trimmed, "%d", &k)
	if perr != nil {
		fmt.Println("ERR")
		return
	}
	if k < 0 {
		k = 0
	}
	if k > 1000 {
		k = 1000
	}

	counts := make(map[string]int)

	// Read the rest of stdin, possibly in multiple lines.
	// Process line by line to handle large input efficiently.
	var word []byte

	flushWord := func() {
		if len(word) > 0 {
			counts[string(word)]++
			word = word[:0]
		}
	}

	for {
		line, err := reader.ReadString('\n')
		// Process line bytes.
		for i := 0; i < len(line); i++ {
			c := line[i]
			if c >= 'A' && c <= 'Z' {
				word = append(word, c+('a'-'A'))
			} else if (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') {
				word = append(word, c)
			} else {
				flushWord()
			}
		}
		if err != nil {
			break
		}
	}
	flushWord()

	type wc struct {
		word  string
		count int
	}

	items := make([]wc, 0, len(counts))
	for w, c := range counts {
		items = append(items, wc{w, c})
	}

	sort.Slice(items, func(i, j int) bool {
		if items[i].count != items[j].count {
			return items[i].count > items[j].count
		}
		return items[i].word < items[j].word
	})

	if k > len(items) {
		k = len(items)
	}

	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for i := 0; i < k; i++ {
		fmt.Fprintf(writer, "%s %d\n", items[i].word, items[i].count)
	}
}
