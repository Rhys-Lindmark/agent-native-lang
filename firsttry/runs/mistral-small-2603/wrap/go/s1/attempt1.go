package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		fmt.Println("ERR")
		os.Exit(0)
	}

	widthStr := strings.TrimSpace(scanner.Text())
	if widthStr == "" {
		fmt.Println("ERR")
		os.Exit(0)
	}

	var width int
	_, err := fmt.Sscanf(widthStr, "%d", &width)
	if err != nil || width < 1 || width > 200 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	var paragraphs [][]string
	var currentParagraph []string
	var currentLineLength int
	var inParagraph bool

	for scanner.Scan() {
		line := scanner.Text()
		words := strings.Fields(line)
		hasWords := len(words) > 0

		if hasWords {
			if !inParagraph && len(currentParagraph) > 0 {
				paragraphs = append(paragraphs, currentParagraph)
				currentParagraph = nil
			}
			inParagraph = true

			for _, word := range words {
				if currentLineLength == 0 {
					// First word on line
					if len(word) > width {
						// Handle overflow by splitting the word
						for len(word) > width {
							currentParagraph = append(currentParagraph, word[:width])
							word = word[width:]
							currentLineLength = 0
						}
						if len(word) > 0 {
							currentParagraph = append(currentParagraph, word)
							currentLineLength = len(word)
						}
					} else {
						currentParagraph = append(currentParagraph, word)
						currentLineLength = len(word)
					}
				} else {
					// Subsequent word - check if it fits
					if currentLineLength+1+len(word) <= width {
						currentParagraph = append(currentParagraph, word)
						currentLineLength += 1 + len(word)
					} else {
						if len(word) > width {
							// Handle overflow by splitting the word
							for len(word) > width {
								currentParagraph = append(currentParagraph, word[:width])
								word = word[width:]
								currentLineLength = 0
							}
							if len(word) > 0 {
								currentParagraph = append(currentParagraph, word)
								currentLineLength = len(word)
							}
						} else {
							currentParagraph = append(currentParagraph, word)
							currentLineLength = len(word)
						}
					}
				}
			}
		} else {
			if inParagraph {
				paragraphs = append(paragraphs, currentParagraph)
				currentParagraph = nil
				currentLineLength = 0
				inParagraph = false
			}
		}
	}

	// Add the last paragraph if exists
	if inParagraph {
		paragraphs = append(paragraphs, currentParagraph)
	}

	// Print the wrapped paragraphs
	for i, paragraph := range paragraphs {
		if i > 0 {
			fmt.Println()
		}
		for j, line := range paragraph {
			if j > 0 {
				fmt.Print(" ")
			}
			fmt.Print(line)
		}
		if len(paragraph) > 0 {
			fmt.Println()
		}
	}
}
