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
	var currentLine []string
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
				// Handle words longer than width
				for len(word) > 0 {
					// Try to fit as much as possible of the word
					available := width - currentLineLength
					if available <= 0 {
						if currentLineLength > 0 {
							currentParagraph = append(currentParagraph, strings.Join(currentLine, " "))
							currentLine = []string{}
							currentLineLength = 0
						}
						available = width
					}

					if len(word) <= available {
						currentLine = append(currentLine, word)
						currentLineLength += len(word)
						word = ""
					} else {
						// Take a chunk of the word
						chunk := word[:available]
						currentLine = append(currentLine, chunk)
						currentParagraph = append(currentParagraph, strings.Join(currentLine, " "))
						currentLine = []string{}
						currentLineLength = 0
						word = word[available:]
					}
				}
			}

			// Add the current line to paragraph if there's content
			if len(currentLine) > 0 {
				currentParagraph = append(currentParagraph, strings.Join(currentLine, " "))
				currentLine = []string{}
				currentLineLength = 0
			}
		} else {
			if inParagraph {
				if len(currentLine) > 0 {
					currentParagraph = append(currentParagraph, strings.Join(currentLine, " "))
					currentLine = []string{}
					currentLineLength = 0
				}
				paragraphs = append(paragraphs, currentParagraph)
				currentParagraph = nil
				inParagraph = false
			}
		}
	}

	// Add the last paragraph if exists
	if inParagraph {
		if len(currentLine) > 0 {
			currentParagraph = append(currentParagraph, strings.Join(currentLine, " "))
		}
		if len(currentParagraph) > 0 {
			paragraphs = append(paragraphs, currentParagraph)
		}
	}

	// Print the wrapped paragraphs
	for i, paragraph := range paragraphs {
		if i > 0 {
			fmt.Println()
		}
		for _, line := range paragraph {
			fmt.Println(line)
		}
	}
}
