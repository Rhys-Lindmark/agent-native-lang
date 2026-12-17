package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strings"
)

type csvError struct{}

func (csvError) Error() string { return "invalid csv" }

var errInvalid = csvError{}

// parseCSV parses the entire input into records.
func parseCSV(data []byte) ([][]string, error) {
	var records [][]string
	var fields []string
	var field []byte
	i := 0
	n := len(data)
	inQuotes := false
	fieldStarted := false // whether current field has begun (for quote-start rule)

	for i < n {
		c := data[i]
		if inQuotes {
			if c == '"' {
				// check for escaped quote
				if i+1 < n && data[i+1] == '"' {
					field = append(field, '"')
					i += 2
					continue
				}
				// closing quote
				inQuotes = false
				i++
				// next char must be , \n or EOF
				if i < n {
					nc := data[i]
					if nc != ',' && nc != '\n' {
						return nil, errInvalid
					}
				}
				continue
			}
			field = append(field, c)
			i++
			continue
		}

		// not in quotes
		if c == '"' {
			if fieldStarted {
				return nil, errInvalid
			}
			// start quoted field
			inQuotes = true
			fieldStarted = true
			i++
			continue
		}

		if c == ',' {
			fields = append(fields, string(field))
			field = field[:0]
			fieldStarted = false
			i++
			continue
		}

		if c == '\n' {
			fields = append(fields, string(field))
			field = field[:0]
			fieldStarted = false
			// check if record is single empty field (empty line)
			if len(fields) == 1 && fields[0] == "" {
				// skip empty line
				fields = nil
				i++
				continue
			}
			records = append(records, fields)
			fields = nil
			i++
			continue
		}

		// regular char
		field = append(field, c)
		fieldStarted = true
		i++
	}

	// end of input
	if inQuotes {
		return nil, errInvalid
	}
	// if we have pending field or fields
	if fieldStarted || len(fields) > 0 || len(field) > 0 {
		fields = append(fields, string(field))
		if len(fields) == 1 && fields[0] == "" {
			// skip empty line
		} else {
			records = append(records, fields)
		}
	}

	return records, nil
}

func main() {
	// Read all stdin
	data, err := io.ReadAll(os.Stdin)
	if err != nil {
		fmt.Println("ERR")
		return
	}

	// Parse first line: G V
	idx := -1
	for i, b := range data {
		if b == '\n' {
			idx = i
			break
		}
	}
	var firstLine string
	var rest []byte
	if idx == -1 {
		firstLine = string(data)
		rest = nil
	} else {
		firstLine = string(data[:idx])
		rest = data[idx+1:]
	}

	// Parse G V
	parts := strings.Split(firstLine, " ")
	if len(parts) != 2 {
		fmt.Println("ERR")
		return
	}
	G := parts[0]
	V := parts[1]
	if G == "" || V == "" {
		fmt.Println("ERR")
		return
	}

	// Parse CSV rest
	records, err := parseCSV(rest)
	if err != nil {
		fmt.Println("ERR")
		return
	}

	if len(records) == 0 {
		fmt.Println("ERR")
		return
	}

	header := records[0]
	seen := make(map[string]bool)
	for _, h := range header {
		if seen[h] {
			fmt.Println("ERR")
			return
		}
		seen[h] = true
	}
	gIdx := -1
	vIdx := -1
	for i, h := range header {
		if h == G {
			gIdx = i
		}
		if h == V {
			vIdx = i
		}
	}
	if gIdx == -1 || vIdx == -1 {
		fmt.Println("ERR")
		return
	}

	sums := make(map[string]int64)
	hasData := false
	for _, rec := range records[1:] {
		if len(rec) != len(header) {
			fmt.Println("ERR")
			return
		}
		hasData = true
		group := rec[gIdx]
		valStr := rec[vIdx]
		val, ok := parseInt(valStr)
		if !ok {
			fmt.Println("ERR")
			return
		}
		sums[group] += val
	}

	if !hasData {
		return
	}

	groups := make([]string, 0, len(sums))
	for g := range sums {
		groups = append(groups, g)
	}
	sort.Strings(groups)

	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	for _, g := range groups {
		fmt.Fprintf(w, "%s\t%d\n", g, sums[g])
	}
}

func parseInt(s string) (int64, bool) {
	if s == "" {
		return 0, false
	}
	i := 0
	neg := false
	if s[0] == '-' {
		neg = true
		i = 1
		if i >= len(s) {
			return 0, false
		}
	}
	var val int64
	for ; i < len(s); i++ {
		c := s[i]
		if c < '0' || c > '9' {
			return 0, false
		}
		val = val*10 + int64(c-'0')
	}
	if neg {
		val = -val
	}
	return val, true
}
