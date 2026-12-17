package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read k from the first line
	line, err := reader.ReadString('\n')
	if err != nil && err != io.EOF {
		fmt.Println("ERR")
		os.Exit(0)
	}
	kStr := strings.TrimSpace(line)
	var k int
	if _, err := fmt.Sscanf(kStr, "%d", &k); err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	// Read the rest of stdin as text
	textBytes, err := io.ReadAll(reader)
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}
	text := string(textBytes)

	// Process the text: convert to lowercase and extract words
	lowerText := strings.ToLower(text)

	wordCount := make(map[string]int)
	var currentWord []byte

	for i := 0; i < len(lowerText); i++ {
		c := lowerText[i]
		if (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') {
			currentWord = append(currentWord, c)
		} else {
			if len(currentWord) > 0 {
				word := string(currentWord)
				wordCount[word]++
				currentWord = currentWord[:0]
			}
		}
	}
	// Don't forget the last word if any
	if len(currentWord) > 0 {
		word := string(currentWord)
		wordCount[word]++
	}

	// Convert map to slice for sorting
	type wordFreq struct {
		word  string
		count int
	}
	var words []wordFreq
	for w, c := range wordCount {
		words = append(words, wordFreq{word: w, count: c})
	}

	// Sort by count descending, then by word ascending byte order
	sort.Slice(words, func(i, j int) bool {
		if words[i].count != words[j].count {
			return words[i].count > words[j].count
		}
		return words[i].word < words[j].word
	})

	// Print up to k words
	outWriter := bufio.NewWriter(os.Stdout)
	defer outWriter.Flush()

	n := k
	if n > len(words) {
		n = len(words)
	}
	for i := 0; i < n; i++ {
		fmt.Fprintf(outWriter, "%s %d\n", words[i].word, words[i].count)
	}
}
