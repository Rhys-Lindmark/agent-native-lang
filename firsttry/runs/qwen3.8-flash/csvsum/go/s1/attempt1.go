package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read first line: G V
	firstLine, err := reader.ReadString('\n')
	if err != nil && err != io.EOF {
		fmt.Println("ERR")
		os.Exit(0)
	}
	firstLine = strings.TrimRight(firstLine, "\r\n")
	parts := strings.SplitN(firstLine, " ", 2)
	if len(parts) != 2 || parts[0] == "" || parts[1] == "" {
		fmt.Println("ERR")
		os.Exit(0)
	}
	groupColName := parts[0]
	valueColName := parts[1]

	// Read the rest of stdin as CSV text
	rest, err := io.ReadAll(reader)
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	csvText := string(rest)

	// Parse CSV records from csvText
	records, ok := parseCSV(csvText)
	if !ok {
		fmt.Println("ERR")
		os.Exit(0)
	}

	if len(records) == 0 {
		// No header record at all - but we need a header. Actually if there are no records, that's invalid because we need a header.
		fmt.Println("ERR")
		os.Exit(0)
	}

	header := records[0]

	// Check header names are distinct
	seen := make(map[string]bool)
	for _, h := range header {
		if seen[h] {
			fmt.Println("ERR")
			os.Exit(0)
		}
		seen[h] = true
	}

	// Find indices for group and value columns
	groupIdx := -1
	valueIdx := -1
	for i, h := range header {
		if h == groupColName {
			groupIdx = i
		}
		if h == valueColName {
			valueIdx = i
		}
	}

	if groupIdx == -1 || valueIdx == -1 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	sums := make(map[string]int64)

	for _, rec := range records[1:] {
		if len(rec) != len(header) {
			fmt.Println("ERR")
			os.Exit(0)
		}
		valStr := rec[valueIdx]
		val, err := strconv.ParseInt(valStr, 10, 64)
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		key := rec[groupIdx]
		sums[key] += val
	}

	if len(sums) == 0 {
		return
	}

	keys := make([]string, 0, len(sums))
	for k := range sums {
		keys = append(keys, k)
	}
	sort.Strings(keys)

	for _, k := range keys {
		fmt.Printf("%s\t%d\n", k, sums[k])
	}
}

// parseCSV parses CSV text into records. Returns records and whether parsing was valid.
// Records end with newline; last record may lack it. Empty line (single empty field) is skipped.
func parseCSV(text string) ([]([]string), bool) {
	var records [][]string
	pos := 0
	n := len(text)

	for pos < n {
		// Try to parse one record starting at pos
		record, newPos, ok := parseRecord(text, pos)
		if !ok {
			return nil, false
		}
		pos = newPos

		// Check if this is an empty record (single empty field from an empty line)
		// An empty line means just \n or \r\n. If the record has exactly one field which is empty,
		// and the original line was empty, skip it.
		// But we need to be careful: a single empty field could also come from a line like just "" quoted?
		// The spec says: "A record that is a single empty field (an empty line) is skipped."
		// So if the raw line content before parsing was empty (just whitespace/newline?), actually "empty line" likely means literally nothing between newlines.
		// Let's check: if the record consists of exactly one field, and that field is empty, we should determine if it came from an actual empty line.
		// For simplicity, let's reconstruct: if the parsed record is [""] and the next char after pos-1 handling... 
		// Actually, let's think differently. An empty line in CSV context typically means two consecutive newlines or a line with just a newline.
		// When we parse a record from position where the remaining text starts with \n, we get an empty field.
		// Let me handle this by checking if the record is [""] and advancing past it without adding.
		if len(record) == 1 && record[0] == "" {
			// This could be an empty line. Skip it.
			continue
		}

		records = append(records, record)
	}

	return records, true
}

// parseRecord parses one CSV record starting at pos. Returns the fields, the new position after consuming the record (including its trailing newline if present), and validity.
func parseRecord(text string, pos int) ([]string, int, bool) {
	n := len(text)
	var fields []string
	fieldStart := pos

	for {
		if pos >= n {
			// End of input reached while expecting more
			// We have a partial field starting at fieldStart
			if pos > fieldStart || len(fields) > 0 {
				// There's content or previous fields, so we have a final field
				f, ok := extractField(text, fieldStart, n)
				if !ok {
					return nil, 0, false
				}
				fields = append(fields, f)
			} else if len(fields) == 0 {
				// Completely empty at end - shouldn't happen since we checked pos < n in caller
				return nil, 0, false
			}
			return fields, n, true
		}

		ch := text[pos]
		if ch == '\n' {
			// End of record
			f, ok := extractField(text, fieldStart, pos)
			if !ok {
				return nil, 0, false
			}
			fields = append(fields, f)
			return fields, pos + 1, true
		} else if ch == ',' {
			// Field separator
			f, ok := extractField(text, fieldStart, pos)
			if !ok {
				return nil, 0, false
			}
			fields = append(fields, f)
			pos++
			fieldStart = pos
		} else {
			// Regular character, continue scanning for comma or newline
			pos++
		}
	}
}

// extractField extracts a single CSV field from text[start:end]. Handles quoting rules.
// Returns the field value and whether it's valid.
func extractField(text string, start, end int) (string, bool) {
	if start >= end {
		return "", true
	}

	s := text[start:end]

	if s[0] == '"' {
		// Quoted field
		// Must find closing quote followed by end-of-field (which is already ensured by how we call this)
		// Inside quotes, "" represents a literal quote
		var result strings.Builder
		i := 1
		for i < len(s) {
			if s[i] == '"' {
				if i+1 < len(s) && s[i+1] == '"' {
					result.WriteByte('"')
					i += 2
				} else {
					// Closing quote
					if i+1 != len(s) {
						// Quote not at end of field - invalid per spec: "the closing quote must be followed by a comma, a newline or the end of input"
						// Since we're extracting up to `end` which is either comma or newline or EOF, if there's anything after the closing quote within this slice, it's invalid.
						return "", false
					}
					return result.String(), true
				}
			} else {
				result.WriteByte(s[i])
				i++
			}
		}
		// Never found closing quote
		return "", false
	} else {
		// Unquoted field
		// A `"` inside an unquoted field is invalid
		for i := 0; i < len(s); i++ {
			if s[i] == '"' {
				return "", false
			}
		}
		return s, true
	}
}
