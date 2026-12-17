package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
	"unicode"
)

type wordCount struct {
	word  string
	count int
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)

	// Read the first line to get k
	if !scanner.Scan() {
		return
	}
	kStr := scanner.Text()
	k, err := strconv.Atoi(kStr)
	if err != nil {
		// If k is not a valid integer, we treat it as 0 or handle as error
		// Based on task, k is 0 <= k <= 1000.
		k = 0
	}

	counts := make(map[string]int)
	
	// Process the rest of the input
	for scanner.Scan() {
		line := scanner.Text()
		
		// We need to extract words: maximal runs of [a-z0-9]
		// Convert A-Z to lowercase and treat others as delimiters
		var currentWord []rune
		for _, r := range line {
			if (r >= 'a' && r <= 'z') || (r >= '0' && r <= '9') {
				currentWord = append(currentWord, r)
			} else if r >= 'A' && r <= 'Z' {
				currentWord = append(currentWord, unicode.ToLower(r))
			} else {
				if len(currentWord) > 0 {
					counts[string(currentWord)]++
					currentWord = currentWord[:0]
				}
			}
		}
		if len(currentWord) > 0 {
			counts[string(currentWord)]++
		}
	}

	// Handle cases where the last line didn't end in a delimiter (handled by loop above)
	// but if the input is massive, scanner.Scan() might fail due to buffer size.
	// For this task, we assume standard scanner limits or use a larger buffer.

	// Convert map to slice for sorting
	list := make([]wordCount, 0, len(counts))
	for w, c := range counts {
		list = append(list, wordCount{w, c})
	}

	// Sort: count descending, then word ascending (byte order)
	sort.Slice(list, func(i, j int) bool {
		if list[i].count != list[j].count {
			return list[i].count > list[j].count
		}
		return list[i].word < list[j].word
	})

	// Print up to k
	for i := 0; i < k && i < len(list); i++ {
		fmt.Printf("%s %d\n", list[i].word, list[i].count)
	}
}

