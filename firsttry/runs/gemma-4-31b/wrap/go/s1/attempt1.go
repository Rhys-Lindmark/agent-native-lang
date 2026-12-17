package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)

	// Read the first line for width W
	if !scanner.Scan() {
		return
	}
	line := scanner.Text()
	if line == "" {
		return
	}

	// Validate W: decimal integer 1-200, no sign, no leading zero
	if len(line) == 0 || (len(line) > 1 && line[0] == '0') {
		fmt.Println("ERR")
		return
	}
	for _, c := range line {
		if c < '0' || c > '9' {
			fmt.Println("ERR")
			return
		}
	}
	w, err := strconv.Atoi(line)
	if err != nil || w < 1 || w > 200 {
		fmt.Println("ERR")
		return
	}

	var paragraphs [][]string
	var currentParagraph []string

	// Read the rest of the input
	for scanner.Scan() {
		text := scanner.Text()
		words := strings.Fields(text)
		if len(words) == 0 {
			if len(currentParagraph) > 0 {
				paragraphs = append(paragraphs, currentParagraph)
				currentParagraph = nil
			}
		} else {
			currentParagraph = append(currentParagraph, words...)
		}
	}
	// Add last paragraph if exists
	if len(currentParagraph) > 0 {
		paragraphs = append(paragraphs, currentParagraph)
	}

	firstPara := true
	for _, para := range paragraphs {
		if !firstPara {
			fmt.Println() // Empty line between paragraphs
		}
		firstPara = false

		var currentLine []string
		currentLen := 0

		for _, word := range para {
			// Handle words longer than W by splitting them
			parts := []string{}
			if len(word) > w {
				for i := 0; i < len(word); i += w {
					end := i + w
					if end > len(word) {
						end = len(word)
					}
					parts = append(parts, word[i:end])
				}
			} else {
				parts = append(parts, word)
			}

			for _, part := range parts {
				// If current line is empty, just add the part
				if currentLen == 0 {
					currentLine = append(currentLine, part)
					currentLen += len(part)
					// If this part exactly filled the line, we can print it now
					if currentLen == w {
						fmt.Println(strings.Join(currentLine, " "))
						currentLine = nil
						currentLen = 0
					}
				} else {
					// Check if word fits with a preceding space
					if currentLen+1+len(part) <= w {
						currentLine = append(currentLine, part)
						currentLen += 1 + len(part)
						if currentLen == w {
							fmt.Println(strings.Join(currentLine, " "))
							currentLine = nil
							currentLen = 0
						}
					} else {
						// Start new line
						fmt.Println(strings.Join(currentLine, " "))
						currentLine = []string{part}
						currentLen = len(part)
						if currentLen == w {
							fmt.Println(strings.Join(currentLine, " "))
							currentLine = nil
							currentLen = 0
						}
					}
				}
			}
		}
		if len(currentLine) > 0 {
			fmt.Println(strings.Join(currentLine, " "))
		}
	}
}
