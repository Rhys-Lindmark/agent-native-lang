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
		// Let's check: if the parsed record is [""] and the next char after pos-1 handling... 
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
	
	for {
		field, newPos, ok := parseField(text, pos)
		if !ok {
			return nil, 0, false
		}
		fields = append(fields, field)
		pos = newPos
		
		if pos >= n {
			// End of input reached
			return fields, pos, true
		}
		
		ch := text[pos]
		if ch == ',' {
			pos++ // consume comma, continue to next field
			continue
		} else if ch == '\n' {
			pos++ // consume newline, record ends
			return fields, pos, true
		} else {
			// Unexpected character after a field (should have been handled by parseField ending at delimiter)
			// This implies parseField didn't stop correctly or there's garbage
			return nil, 0, false
		}
	}
}

// parseField parses a single CSV field starting at pos.
// It returns the field value, the new position (after the field, pointing to delimiter or EOF), and validity.
func parseField(text string, pos int) (string, int, bool) {
	n := len(text)
	start := pos
	
	if pos >= n {
		return "", pos, true
	}
	
	if text[pos] == '"' {
		// Quoted field
		pos++ // skip opening quote
		var result strings.Builder
		for pos < n {
			if text[pos] == '"' {
				if pos+1 < n && text[pos+1] == '"' {
					result.WriteByte('"')
					pos += 2
				} else {
					// Closing quote found
					pos++ // skip closing quote
					// Now check what follows: must be ',', '\n', or EOF
					if pos >= n {
						return result.String(), pos, true
					}
					if text[pos] == ',' || text[pos] == '\n' {
						return result.String(), pos, true
					}
					// Invalid: quote followed by something else
					return "", 0, false
				}
			} else {
				result.WriteByte(text[pos])
				pos++
			}
		}
		// Never found closing quote
		return "", 0, false
	} else {
		// Unquoted field
		for pos < n {
			if text[pos] == ',' || text[pos] == '\n' {
				break
			}
			if text[pos] == '"' {
				// Quote inside unquoted field is invalid
				return "", 0, false
			}
			pos++
		}
		return text[start:pos], pos, true
	}
}
