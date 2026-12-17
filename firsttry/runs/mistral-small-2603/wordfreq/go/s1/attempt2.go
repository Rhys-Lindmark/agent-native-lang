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
	if err := run(os.Stdin, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, "ERR")
	}
}

func run(in io.Reader, out io.Writer) error {
	scanner := bufio.NewScanner(in)
	if !scanner.Scan() {
		return nil // empty input
	}

	var k int
	_, err := fmt.Sscanf(scanner.Text(), "%d", &k)
	if err != nil {
		return err
	}

	wordCounts := make(map[string]int)
	for scanner.Scan() {
		line := scanner.Text()
		words := strings.FieldsFunc(line, func(r rune) bool {
			return !isWordChar(r)
		})
		for _, word := range words {
			word = strings.ToLower(word)
			if word != "" {
				wordCounts[word]++
			}
		}
	}

	type wordCount struct {
		word  string
		count int
	}

	counts := make([]wordCount, 0, len(wordCounts))
	for word, count := range wordCounts {
		counts = append(counts, wordCount{word, count})
	}

	sort.Slice(counts, func(i, j int) bool {
		if counts[i].count != counts[j].count {
			return counts[i].count > counts[j].count
		}
		return counts[i].word < counts[j].word
	})

	if k > len(counts) {
		k = len(counts)
	}

	for i := 0; i < k; i++ {
		fmt.Fprintf(out, "%s %d\n", counts[i].word, counts[i].count)
	}

	return nil
}

func isWordChar(r rune) bool {
	return unicode.IsLetter(r) || unicode.IsDigit(r)
}
