package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strings"
)

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run() error {
	stdin := bufio.NewReader(os.Stdin)
	firstLine, err := stdin.ReadString('\n')
	if err != nil && err != io.EOF {
		return err
	}

	wStr := strings.TrimSpace(firstLine)
	if wStr == "" {
		fmt.Println("ERR")
		return nil
	}

	var w int
	_, err = fmt.Sscanf(wStr, "%d", &w)
	if err != nil || w < 1 || w > 200 {
		fmt.Println("ERR")
		return nil
	}

	// Read the rest of input
	rest, err := io.ReadAll(stdin)
	if err != nil {
		return err
	}

	// Split into lines and process paragraphs
	lines := strings.Split(string(rest), "\n")
	var paragraphs [][]string
	var currentPara []string

	for _, line := range lines {
		trimmed := strings.TrimSpace(line)
		if trimmed == "" {
			if len(currentPara) > 0 {
				paragraphs = append(paragraphs, currentPara)
				currentPara = nil
			}
		} else {
			words := strings.Fields(trimmed)
			currentPara = append(currentPara, words...)
		}
	}
	if len(currentPara) > 0 {
		paragraphs = append(paragraphs, currentPara)
	}

	// Process and print each paragraph
	for i, para := range paragraphs {
		if i > 0 {
			fmt.Println()
		}
		if len(para) == 0 {
			continue
		}

		var currentLine strings.Builder
		for _, word := range para {
			if currentLine.Len() == 0 {
				// First word on line
				if len(word) <= w {
					currentLine.WriteString(word)
				} else {
					// Word longer than width - output in chunks
					for len(word) > w {
						fmt.Println(word[:w])
						word = word[w:]
					}
					currentLine.WriteString(word)
				}
			} else {
				// Not first word on line
				if currentLine.Len()+1+len(word) <= w {
					currentLine.WriteByte(' ')
					currentLine.WriteString(word)
				} else {
					fmt.Println(currentLine.String())
					currentLine.Reset()
					if len(word) <= w {
						currentLine.WriteString(word)
					} else {
						// Word longer than width
						for len(word) > w {
							fmt.Println(word[:w])
							word = word[w:]
						}
						if len(word) > 0 {
							currentLine.WriteString(word)
						}
					}
				}
			}
		}

		// Output any remaining line
		if currentLine.Len() > 0 {
			fmt.Println(currentLine.String())
		}
	}

	return nil
}
