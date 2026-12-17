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
	wStr := strings.TrimSpace(scanner.Text())
	if wStr == "" {
		fmt.Println("ERR")
		return
	}

	// Validation: decimal integer 1-200, no sign, no leading zero
	if len(wStr) > 0 && wStr[0] == '0' {
		fmt.Println("ERR")
		return
	}
	w, err := strconv.Atoi(wStr)
	if err != nil || w < 1 || w > 200 {
		fmt.Println("ERR")
		return
	}
	// Ensure no signs were present (Atoi allows +/-)
	for _, char := range wStr {
		if char < '0' || char > '9' {
			fmt.Println("ERR")
			return
		}
	}

	var inParagraph bool
	var firstParagraph bool
	var currentLine []string
	var currentLen int

	flushLine := func() {
		if len(currentLine) > 0 {
			fmt.Println(strings.Join(currentLine, " "))
			currentLine = nil
			currentLen = 0
		}
	}

	for scanner.Scan() {
		line := scanner.Text()
		words := strings.Fields(line)

		if len(words) == 0 {
			// End of a paragraph if we were in one
			if inParagraph {
				flushLine()
				inParagraph = false
			}
			continue
		}

		// Start of a new paragraph or continuation
		if !inParagraph {
			if !firstParagraph {
				fmt.Println() // Print empty line between paragraphs
			}
			firstParagraph = false
			inParagraph = true
		}

		for _, word := range words {
			wordLen := len(word)

			// Case 1: Word fits on current line (including space)
			if currentLen > 0 && currentLen+1+wordLen <= w {
				currentLine = append(currentLine, word)
				currentLen += 1 + wordLen
			} else if currentLen == 0 && wordLen <= w {
				// Case 2: Word fits on a fresh line
				currentLine = append(currentLine, word)
				currentLen = wordLen
			} else {
				// Case 3: Word is too long or needs a new line
				flushLine()

				// Split word into pieces of exactly W characters
				for len(word) > w {
					fmt.Println(word[:w])
					word = word[w:]
				}
				
				// The remainder of the long word (or the whole word if it was <= W)
				currentLine = append(currentLine, word)
				currentLen = len(word)
			}
		}
	}

	// Final flush
	if inParagraph {
		flushLine()
	}
}

