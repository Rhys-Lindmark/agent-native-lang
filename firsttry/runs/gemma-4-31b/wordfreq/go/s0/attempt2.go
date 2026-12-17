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
		return
	}

	k, err := strconv.Atoi(line)
	if err != nil {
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
			var word strings.Builder
			word.WriteRune(r)
			
			for {
				nextR, _, err := reader.ReadRune()
				if err != nil {
					if err == io.EOF {
						break
					}
					break
				}
				
				// Normalize to lowercase for check and storage
				normR := nextR
				if normR >= 'A' && normR <= 'Z' {
					normR = normR + ('a' - 'A')
				}
				
				if (normR >= 'a' && normR <= 'z') || (normR >= '0' && normR <= '9') {
					word.WriteRune(normR)
				} else {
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
