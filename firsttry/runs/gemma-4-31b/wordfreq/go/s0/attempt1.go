package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"strings"
	"unicode"
)

type wordFreq struct {
	word  string
	count int
}

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read the first line to get k
	line, err := reader.ReadString('\n')
	if err != nil && line == "" {
		return
	}

	line = strings.TrimSpace(line)
	if line == "" {
		// Handle case where first line is empty but input continues
		// though task implies first line is k.
		return
	}

	k, err := strconv.Atoi(line)
	if err != nil {
		// If k is not a valid integer, the problem doesn't specify, 
		// but we follow the "exit 0" rule.
		return
	}

	if k <= 0 {
		return
	}

	counts := make(map[string]int)

	// Process the rest of stdin
	for {
		r, _, err := reader.ReadRune()
		if err != nil {
			if err == io.EOF {
				break
			}
			break
		}

		// Convert to lowercase if it's an uppercase letter
		if r >= 'A' && r <= 'Z' {
			r = r + ('a' - 'A')
		}

		// Check if it's [a-z0-9]
		if (r >= 'a' && r <= 'z') || (r >= '0' && r <= '9') {
			// Start of a word or continuation
			var word strings.Builder
			word.WriteRune(r)
			
			// Peek/Read until non-word character
			for {
				nextR, _, err := reader.ReadRune()
				if err != nil {
					if err == io.EOF {
						break
					}
					break
				}
				if (nextR >= 'A' && nextR <= 'Z') {
					nextR = nextR + ('a' - 'A')
				}
				if (nextR >= 'a' && nextR <= 'z') || (nextR >= '0' && nextR <= '9') {
					word.WriteRune(nextR)
				} else {
					// Not a word char, put it back (not possible with bufio.ReadRune 
					// without UnreadRune), so we handle it by breaking and 
					// since we are in a loop, we must handle the "consumed" non-word char.
					// Actually, the easiest way is to use UnreadRune.
					reader.UnreadRune()
					break
				}
			}
			counts[word.String()]++
		}
	}

	// Convert map to slice for sorting
	freqs := make([]wordFreq, 0, len(counts))
	for w, c := range counts {
		freqs = append(freqs, wordFreq{w, c})
	}

	// Sort: count descending, then word ascending (byte order)
	sort.Slice(freqs, func(i, j int) bool {
		if freqs[i].count != freqs[j].count {
			return freqs[i].count > freqs[j].count
		}
		return freqs[i].word < freqs[j].word
	})

	// Print up to k
	for i := 0; i < len(freqs) && i < k; i++ {
		fmt.Printf("%s %d\n", freqs[i].word, freqs[i].count)
	}
}

// Note: The logic above handles the "maximal run" and "A-Z to lowercase" 
// requirements using bufio.Reader's UnreadRune to ensure no characters are skipped.
