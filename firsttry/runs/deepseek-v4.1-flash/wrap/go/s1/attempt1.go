package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
)

func main() {
	data, _ := io.ReadAll(os.Stdin)
	s := string(data)

	// Parse first line
	nl := strings.IndexByte(s, '\n')
	var firstLine string
	var rest string
	if nl == -1 {
		firstLine = s
		rest = ""
	} else {
		firstLine = s[:nl]
		rest = s[nl+1:]
	}
	// Remove trailing \r if present
	firstLine = strings.TrimSuffix(firstLine, "\r")

	// Validate width
	if len(firstLine) == 0 {
		fmt.Println("ERR")
		return
	}
	for i := 0; i < len(firstLine); i++ {
		if firstLine[i] < '0' || firstLine[i] > '9' {
			fmt.Println("ERR")
			return
		}
	}
	if len(firstLine) > 1 && firstLine[0] == '0' {
		fmt.Println("ERR")
		return
	}
	w, err := strconv.Atoi(firstLine)
	if err != nil || w < 1 || w > 200 {
		fmt.Println("ERR")
		return
	}

	// Split rest into paragraphs. A paragraph is a run of lines containing at least one word.
	// Lines separated by \n. Handle \r\n.
	lines := strings.Split(rest, "\n")
	// Strip trailing \r
	for i := range lines {
		lines[i] = strings.TrimSuffix(lines[i], "\r")
	}

	var paragraphs [][]string // each paragraph is list of words
	var curWords []string
	for _, line := range lines {
		words := strings.Fields(line)
		if len(words) == 0 {
			if len(curWords) > 0 {
				paragraphs = append(paragraphs, curWords)
				curWords = nil
			}
		} else {
			curWords = append(curWords, words...)
		}
	}
	if len(curWords) > 0 {
		paragraphs = append(paragraphs, curWords)
	}

	if len(paragraphs) == 0 {
		return
	}

	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	for pi, words := range paragraphs {
		if pi > 0 {
			out.WriteByte('\n')
		}
		wrapParagraph(out, words, w)
	}
}

func wrapParagraph(out *bufio.Writer, words []string, w int) {
	// current line content as string builder-ish; track length
	var line []byte
	for _, word := range words {
		for len(word) > w {
			// Word longer than W: if current line non-empty, flush it first
			if len(line) > 0 {
				out.Write(line)
				out.WriteByte('\n')
				line = line[:0]
			}
			// Cut piece of exactly W chars
			out.WriteString(word[:w])
			out.WriteByte('\n')
			word = word[w:]
		}
		// Now len(word) <= w
		if len(word) == 0 {
			continue
		}
		if len(line) == 0 {
			line = append(line, word...)
		} else if len(line)+1+len(word) <= w {
			line = append(line, ' ')
			line = append(line, word...)
		} else {
			out.Write(line)
			out.WriteByte('\n')
			line = line[:0]
			line = append(line, word...)
		}
	}
	if len(line) > 0 {
		out.Write(line)
		out.WriteByte('\n')
	}
}
