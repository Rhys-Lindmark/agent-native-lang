package main

import (
	"bufio"
	"bytes"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
)

func main() {
	if err := run(os.Stdin, os.Stdout); err != nil {
		fmt.Fprintln(os.Stdout, "ERR")
	}
	os.Exit(0)
}

func run(r io.Reader, w io.Writer) error {
	scanner := bufio.NewScanner(r)
	scanner.Buffer(make([]byte, 0, 64*1024), 10*1024*1024)

	// Read first line (G V)
	if !scanner.Scan() {
		return nil // no input is valid
	}
	headerLine := scanner.Text()
	parts := strings.SplitN(headerLine, " ", 2)
	if len(parts) != 2 {
		return fmt.Errorf("invalid header")
	}
	groupCol := parts[0]
	valueCol := parts[1]

	// Read CSV header
	if !scanner.Scan() {
		return fmt.Errorf("missing CSV header")
	}
	csvHeader := scanner.Text()
	headerFields, err := parseCSVLine(csvHeader)
	if err != nil {
		return fmt.Errorf("invalid CSV header: %v", err)
	}

	// Find column indices
	groupIdx := -1
	valueIdx := -1
	groupFound := false
	valueFound := false
	for i, field := range headerFields {
		if field == groupCol {
			groupIdx = i
			groupFound = true
		}
		if field == valueCol {
			valueIdx = i
			valueFound = true
		}
	}
	if !groupFound || !valueFound {
		return fmt.Errorf("missing columns")
	}
	if groupIdx == valueIdx {
		return fmt.Errorf("same column for group and value")
	}

	// Process data records
	groups := make(map[string]int64)
	for scanner.Scan() {
		line := scanner.Text()
		if strings.TrimSpace(line) == "" {
			continue
		}

		fields, err := parseCSVLine(line)
		if err != nil {
			return fmt.Errorf("invalid CSV record: %v", err)
		}
		if len(fields) != len(headerFields) {
			return fmt.Errorf("record field count mismatch")
		}

		group := fields[groupIdx]
		valueStr := fields[valueIdx]

		value, err := strconv.ParseInt(valueStr, 10, 64)
		if err != nil {
			return fmt.Errorf("invalid value: %v", err)
		}

		groups[group] += value
	}

	if err := scanner.Err(); err != nil {
		return err
	}

	// Output results
	var output strings.Builder
	for group, sum := range groups {
		output.WriteString(group)
		output.WriteByte('\t')
		output.WriteString(strconv.FormatInt(sum, 10))
		output.WriteByte('\n')
	}

	// Sort by group value (byte order)
	lines := strings.Split(output.String(), "\n")
	if len(lines) > 0 && lines[len(lines)-1] == "" {
		lines = lines[:len(lines)-1]
	}

	// Simple bubble sort for small number of groups
	for i := 0; i < len(lines); i++ {
		for j := 0; j < len(lines)-i-1; j++ {
			if lines[j] > lines[j+1] {
				lines[j], lines[j+1] = lines[j+1], lines[j]
			}
		}
	}

	fmt.Fprint(w, strings.Join(lines, "\n"))
	return nil
}

func parseCSVLine(line string) ([]string, error) {
	var fields []string
	var buf bytes.Buffer
	inQuote := false
	prevChar := byte(0)

	for i := 0; i < len(line); i++ {
		c := line[i]

		if inQuote {
			if c == '"' {
				if i+1 < len(line) && line[i+1] == '"' {
					buf.WriteByte('"')
					i++
				} else {
					inQuote = false
				}
			} else {
				buf.WriteByte(c)
			}
		} else {
			if c == '"' {
				// Check if quote is at start of field
				if i > 0 && line[i-1] != ',' {
					return nil, fmt.Errorf("quote not at start of field")
				}
				inQuote = true
			} else if c == ',' {
				fields = append(fields, buf.String())
				buf.Reset()
				prevChar = c
			} else {
				buf.WriteByte(c)
				prevChar = c
			}
		}
	}

	// Add last field
	fields = append(fields, buf.String())

	// Check for unterminated quote
	if inQuote {
		return nil, fmt.Errorf("unterminated quote")
	}

	// Check if last character was a comma (empty last field)
	if len(line) > 0 && line[len(line)-1] == ',' {
		fields = append(fields, "")
	}

	return fields, nil
}
