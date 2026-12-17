package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func isWordChar(c byte) bool {
	return c != ' ' && c != '\n' && c != '\r'
}

func extractWords(line string) []string {
	var words []string
	i := 0
	n := len(line)
	for i < n {
		// Skip non-word characters (spaces, etc.)
		for i < n && !isWordChar(line[i]) {
			i++
		}
		if i >= n {
			break
		}
		start := i
		for i < n && isWordChar(line[i]) {
			i++
		}
		words = append(words, line[start:i])
	}
	return words
}

func wrapParagraph(words []string, W int) []string {
	var lines []string
	if len(words) == 0 {
		return lines
	}

	currentLine := ""

	addWordToLine := func(word string) {
		if currentLine == "" {
			// Start with the word on a new line
			if len(word) <= W {
				currentLine = word
			} else {
				// Word longer than W: cut into pieces of exactly W chars
				for len(word) > W {
					lines = append(lines, word[:W])
					word = word[W:]
				}
				// The remainder (if any) starts the next line
				if len(word) > 0 {
					currentLine = word
				} else {
					currentLine = ""
				}
			}
		} else {
			// Try to add with a space
			if len(currentLine)+1+len(word) <= W {
				currentLine += " " + word
			} else {
				// Need to start a new line
				lines = append(lines, currentLine)
				currentLine = ""
				// Now add the word to an empty line
				if len(word) <= W {
					currentLine = word
				} else {
					// Word longer than W
					for len(word) > W {
						lines = append(lines, word[:W])
						word = word[W:]
					}
					if len(word) > 0 {
						currentLine = word
					} else {
						currentLine = ""
					}
				}
			}
		}
	}

	for _, word := range words {
		addWordToLine(word)
	}

	if currentLine != "" {
		lines = append(lines, currentLine)
	}

	return lines
}

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read first line for width
	firstLine, err := reader.ReadString('\n')
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}
	firstLine = strings.TrimRight(firstLine, "\r\n")

	W, err := strconv.Atoi(firstLine)
	if err != nil || W < 1 || W > 200 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	// Check for leading zeros or sign issues - Atoi handles this mostly, but let's be careful
	// The spec says: decimal integer from 1 to 200 with no sign and no leading zero.
	// strconv.Atoi would accept "+10" or "-10", so we need stricter validation.
	if len(firstLine) == 0 {
		fmt.Println("ERR")
		os.Exit(0)
	}
	for _, c := range firstLine {
		if c < '0' || c > '9' {
			fmt.Println("ERR")
			os.Exit(0)
		}
	}
	if len(firstLine) > 1 && firstLine[0] == '0' {
		fmt.Println("ERR")
		os.Exit(0)
	}
	// Re-parse after validation
	W, _ = strconv.Atoi(firstLine)
	if W < 1 || W > 200 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	// Read remaining input
	var allText []string
	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			if len(line) > 0 {
				allText = append(allText, line)
			}
			break
		}
		allText = append(allText, line)
	}

	// Parse paragraphs: runs of lines that contain at least one word, separated by lines with no words
	type paragraph struct {
		words []string
	}

	var paragraphs []paragraph
	var currentParaWords []string
	inParagraph := false

	for _, rawLine := range allText {
		// Remove trailing newline/carriage return for processing
		line := strings.TrimRight(rawLine, "\r\n")
		words := extractWords(line)
		if len(words) > 0 {
			if !inParagraph {
				inParagraph = true
				currentParaWords = nil
			}
			currentParaWords = append(currentParaWords, words...)
		} else {
			if inParagraph {
				paragraphs = append(paragraphs, paragraph{currentParaWords})
				currentParaWords = nil
				inParagraph = false
			}
		}
	}
	if inParagraph {
		paragraphs = append(paragraphs, paragraph{currentParaWords})
	}

	// Wrap each paragraph and output
	for i, para := range paragraphs {
		wrappedLines := wrapParagraph(para.words, W)
		for _, wl := range wrappedLines {
			fmt.Println(wl)
		}
		if i < len(paragraphs)-1 {
			fmt.Println()
		}
	}

	os.Exit(0)
}
