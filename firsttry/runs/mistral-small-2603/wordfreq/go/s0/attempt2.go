package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strings"
	"unicode"
)

func main() {
	if err := realMain(os.Stdin, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, "ERR")
		os.Exit(0)
	}
}

func realMain(r io.Reader, w io.Writer) error {
	scanner := bufio.NewScanner(r)
	if !scanner.Scan() {
		fmt.Fprintln(w, "")
		return nil
	}
	var k int
	_, err := fmt.Sscanf(scanner.Text(), "%d", &k)
	if err != nil {
		return err
	}

	wordCount := make(map[string]int)
	for scanner.Scan() {
		line := scanner.Text()
		words := splitWords(line)
		for _, word := range words {
			wordCount[word]++
		}
	}

	if err := scanner.Err(); err != nil {
		return err
	}

	// Convert map to slice for sorting
	type pair struct {
		word  string
		count int
	}
	pairs := make([]pair, 0, len(wordCount))
	for word, cnt := range wordCount {
		pairs = append(pairs, pair{word, cnt})
	}

	// Sort by count descending, then word ascending
	sort.Slice(pairs, func(i, j int) bool {
		if pairs[i].count != pairs[j].count {
			return pairs[i].count > pairs[j].count
		}
		return pairs[i].word < pairs[j].word
	})

	limit := k
	if limit > len(pairs) {
		limit = len(pairs)
	}

	for i := 0; i < limit; i++ {
		fmt.Fprintf(w, "%s %d\n", pairs[i].word, pairs[i].count)
	}

	return nil
}

func splitWords(s string) []string {
	var words []string
	var current strings.Builder

	for _, r := range s {
		if isWordChar(r) {
			current.WriteRune(unicode.ToLower(r))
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

func isWordChar(r rune) bool {
	return ('a' <= r && r <= 'z') || ('0' <= r && r <= '9') || ('A' <= r && r <= 'Z')
}
