package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read first line for width.
	firstLine, err := reader.ReadString('\n')
	if err != nil && firstLine == "" {
		fmt.Println("ERR")
		return
	}
	firstLine = strings.TrimRight(firstLine, "\r\n")

	width, ok := parseWidth(firstLine)
	if !ok {
		fmt.Println("ERR")
		return
	}

	// Read rest of input.
	var sb strings.Builder
	buf := make([]byte, 4096)
	for {
		n, err := reader.Read(buf)
		if n > 0 {
			sb.Write(buf[:n])
		}
		if err != nil {
			break
		}
	}
	rest := sb.String()

	// Split into paragraphs: lines that contain at least one word.
	// A word is a maximal run of non-space, non-newline characters.
	lines := strings.Split(rest, "\n")

	var paragraphs [][]string
	var current []string
	for _, line := range lines {
		words := splitWords(line)
		if len(words) == 0 {
			if len(current) > 0 {
				paragraphs = append(paragraphs, current)
				current = nil
			}
		} else {
			current = append(current, words...)
		}
	}
	if len(current) > 0 {
		paragraphs = append(paragraphs, current)
	}

	if len(paragraphs) == 0 {
		return
	}

	var out strings.Builder
	for pi, words := range paragraphs {
		if pi > 0 {
			out.WriteString("\n")
		}
		wrapped := wrapParagraph(words, width)
		for _, l := range wrapped {
			out.WriteString(l)
			out.WriteString("\n")
		}
	}
	os.Stdout.WriteString(out.String())
}

func parseWidth(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	if s[0] == '0' {
		return 0, false
	}
	w := 0
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c < '0' || c > '9' {
			return 0, false
		}
		w = w*10 + int(c-'0')
		if w > 200 {
			return 0, false
		}
	}
	if w < 1 {
		return 0, false
	}
	return w, true
}

func splitWords(line string) []string {
	var words []string
	i := 0
	n := len(line)
	for i < n {
		// skip spaces
		for i < n && line[i] == ' ' {
			i++
		}
		if i >= n {
			break
		}
		start := i
		for i < n && line[i] != ' ' {
			i++
		}
		words = append(words, line[start:i])
	}
	return words
}

func wrapParagraph(words []string, width int) []string {
	var result []string
	var curLine strings.Builder
	curLen := 0
	lineEmpty := true

	flush := func() {
		result = append(result, curLine.String())
		curLine.Reset()
		curLen = 0
		lineEmpty = true
	}

	for _, w := range words {
		if len(w) > width {
			// Long word: if current line non-empty, flush first.
			if !lineEmpty {
				flush()
			}
			// Cut into pieces of exactly width, each on its own line.
			// The remainder (if any) begins the next line.
			pos := 0
			for len(w)-pos > width {
				result = append(result, w[pos:pos+width])
				pos += width
			}
			// remainder
			rem := w[pos:]
			if len(rem) > 0 {
				curLine.WriteString(rem)
				curLen = len(rem)
				lineEmpty = false
			}
			continue
		}

		if lineEmpty {
			curLine.WriteString(w)
			curLen = len(w)
			lineEmpty = false
		} else if curLen+1+len(w) <= width {
			curLine.WriteString(" ")
			curLine.WriteString(w)
			curLen += 1 + len(w)
		} else {
			flush()
			curLine.WriteString(w)
			curLen = len(w)
			lineEmpty = false
		}
	}
	if !lineEmpty {
		flush()
	}
	return result
}
