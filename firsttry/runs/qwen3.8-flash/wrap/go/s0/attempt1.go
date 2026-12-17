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

// splitWordsAndLines splits text into a slice of items, each being either:
// - a word (maximal run of non-space, non-newline chars)
// - a line break (newline or end-of-input marker for empty lines)
// We'll represent this as a list of tokens where each token is either a word string or an empty-line indicator.
// Actually, let's think differently: we need to identify paragraphs.
// A paragraph is a run of lines that contain at least one word.
// Lines are separated by newlines.
// Empty lines (no words) separate paragraphs.

type Paragraph struct {
	Words []string // all words in the paragraph, in order
}

func parseParagraphs(text string) []Paragraph {
	var paragraphs []Paragraph
	lines := strings.Split(text, "\n")
	
	var currentWords []string
	inParagraph := false
	
	for _, line := range lines {
		wordsInLine := extractWords(line)
		if len(wordsInLine) > 0 {
			if !inParagraph {
				inParagraph = true
				currentWords = nil
			}
			currentWords = append(currentWords, wordsInLine...)
		} else {
			if inParagraph {
				paragraphs = append(paragraphs, Paragraph{Words: currentWords})
				inParagraph = false
				currentWords = nil
			}
		}
	}
	if inParagraph {
		paragraphs = append(paragraphs, Paragraph{Words: currentWords})
	}
	
	return paragraphs
}

func extractWords(line string) []string {
	var words []string
	i := 0
	n := len(line)
	for i < n {
		if line[i] == ' ' || line[i] == '\t' || line[i] == '\r' {
			i++
			continue
		}
		start := i
		for i < n && line[i] != ' ' && line[i] != '\t' && line[i] != '\r' {
			i++
		}
		words = append(words, line[start:i])
	}
	return words
}

func wrapParagraph(words []string, width int) []string {
	if len(words) == 0 {
		return nil
	}
	
	var lines []string
	var currentLine []string
	currentLen := 0
	
	for _, word := range words {
		wordLen := len(word)
		
		if wordLen > width {
			// Word longer than width
			// First, flush current line if not empty
			if currentLen > 0 {
				lines = append(lines, strings.Join(currentLine, " "))
				currentLine = nil
				currentLen = 0
			}
			
			// Cut the long word into pieces of exactly width characters
			for pos := 0; pos < wordLen; pos += width {
				end := pos + width
				if end > wordLen {
					end = wordLen
				}
				piece := word[pos:end]
				if end-pos == width {
					// Full piece, put on its own line
					lines = append(lines, piece)
				} else {
					// Remainder shorter than width, starts a new line and may have more words after it
					currentLine = []string{piece}
					currentLen = len(piece)
				}
			}
		} else {
			// Normal word
			newLen := currentLen
			if currentLen > 0 {
				newLen += 1 + wordLen // space + word
			} else {
				newLen = wordLen
			}
			
			if newLen <= width {
				// Fits on current line
				currentLine = append(currentLine, word)
				currentLen = newLen
			} else {
				// Doesn't fit, start new line
				if currentLen > 0 {
					lines = append(lines, strings.Join(currentLine, " "))
				}
				currentLine = []string{word}
				currentLen = wordLen
			}
		}
	}
	
	if currentLen > 0 {
		lines = append(lines, strings.Join(currentLine, " "))
	}
	
	return lines
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	
	// Read first line for width
	firstLine, err := reader.ReadString('\n')
	if err != nil && firstLine == "" {
		fmt.Println("ERR")
		return
	}
	firstLine = strings.TrimRight(firstLine, "\r\n")
	
	w, err := strconv.Atoi(firstLine)
	if err != nil || w < 1 || w > 200 {
		fmt.Println("ERR")
		return
	}
	// Check no leading zero and no sign: Atoi handles most, but let's verify format
	if len(firstLine) > 1 && firstLine[0] == '0' {
		fmt.Println("ERR")
		return
	}
	if firstLine[0] == '+' || firstLine[0] == '-' {
		fmt.Println("ERR")
		return
	}
	
	// Read rest of input
	var sb strings.Builder
	buf := make([]byte, 4096)
	for {
		n, readErr := reader.Read(buf)
		sb.Write(buf[:n])
		if readErr != nil {
			break
		}
	}
	text := sb.String()
	
	paragraphs := parseParagraphs(text)
	
	if len(paragraphs) == 0 {
		return
	}
	
	var outputLines []string
	for i, p := range paragraphs {
		wrapped := wrapParagraph(p.Words, w)
		outputLines = append(outputLines, wrapped...)
		if i < len(paragraphs)-1 {
			outputLines = append(outputLines, "") // empty line between paragraphs
		}
	}
	
	for _, line := range outputLines {
		fmt.Println(line)
	}
}
