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
	wStr := scanner.Text()
	// The task says "no leading zero", "no sign", "decimal integer 1 to 200"
	if wStr == "" || (len(wStr) > 1 && wStr[0] == '0') || (len(wStr) == 1 && wStr[0] == '0') {
		fmt.Println("ERR")
		return
	}
	for _, char := range wStr {
		if char < '0' || char > '9' {
			fmt.Println("ERR")
			return
		}
	}
	w, err := strconv.Atoi(wStr)
	if err != nil || w < 1 || w > 200 {
		fmt.Println("ERR")
		return
	}

	var inParagraph bool
	var firstParagraph bool = true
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
			if inParagraph {
				flushLine()
				inParagraph = false
			}
			continue
		}

		// Paragraph start logic
		if !inParagraph {
			if !firstParagraph {
				fmt.Println() // Separate paragraphs by one empty line
			}
			firstParagraph = false
			inParagraph = true
		}

		for _, word := range words {
			wordLen := len(word)

			if currentLen > 0 && currentLen+1+wordLen <= w {
				// Fits on current line
				currentLine = append(currentLine, word)
				currentLen += 1 + wordLen
			} else if currentLen == 0 && wordLen <= w {
				// Fits on fresh line
				currentLine = append(currentLine, word)
				currentLen = wordLen
			} else {
				// Must start new line or split
				flushLine()

				// Handle words longer than W
				for len(word) > w {
					fmt.Println(word[:w])
					word = word[w:]
				}
				
				// The remainder (or the word if it was <= W)
				currentLine = append(currentLine, word)
				currentLen = len(word)
			}
		}
	}

	if inParagraph {
		flushLine()
	}
}
