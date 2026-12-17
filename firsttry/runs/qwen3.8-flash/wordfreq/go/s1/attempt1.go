package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"strings"
)

func isWordChar(c byte) bool {
	return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')
}

func toLower(c byte) byte {
	if c >= 'A' && c <= 'Z' {
		return c + ('a' - 'A')
	}
	return c
}

func extractWords(text string) []string {
	var words []string
	var current strings.Builder
	for i := 0; i < len(text); i++ {
		c := text[i]
		lc := toLower(c)
		if isWordChar(lc) {
			current.WriteByte(lc)
		} else {
			if current.Len() > 0 {
				words = append(words, current.String())
				current.Reset()
			}
		}
	}
	if current.Len() > 0 {
		words = append(words, current.String())
	}
	return words
}

type wordCount struct {
	word  string
	count int
}

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read first line for k
	line, err := reader.ReadString('\n')
	if err != nil && err != io.EOF {
		fmt.Println("ERR")
		os.Exit(0)
	}
	line = strings.TrimRight(line, "\r\n")
	k, err := strconv.Atoi(strings.TrimSpace(line))
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	// Read the rest of stdin as text
	var textBuilder strings.Builder
	buf := make([]byte, 4096)
	for {
		n, err := reader.Read(buf)
		if n > 0 {
			textBuilder.Write(buf[:n])
		}
		if err == io.EOF {
			break
		}
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
	}

	text := textBuilder.String()
	words := extractWords(text)

	// Count frequencies
	freq := make(map[string]int)
	for _, w := range words {
		freq[w]++
	}

	// Convert to slice for sorting
	var entries []wordCount
	for w, c := range freq {
		entries = append(entries, wordCount{word: w, count: c})
	}

	// Sort by count descending, then by word ascending (byte order)
	sort.Slice(entries, func(i, j int) bool {
		if entries[i].count != entries[j].count {
			return entries[i].count > entries[j].count
		}
		return entries[i].word < entries[j].word
	})

	// Print up to k results
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	limit := k
	if limit > len(entries) {
		limit = len(entries)
	}

	for i := 0; i < limit; i++ {
		fmt.Fprintf(out, "%s %d\n", entries[i].word, entries[i].count)
	}
}
