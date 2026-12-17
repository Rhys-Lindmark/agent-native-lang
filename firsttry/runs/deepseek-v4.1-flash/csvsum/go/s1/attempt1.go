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

type parser struct {
	r   *bufio.Reader
	eof bool
}

func (p *parser) readByte() (byte, bool) {
	b, err := p.r.ReadByte()
	if err != nil {
		p.eof = true
		return 0, false
	}
	return b, true
}

func (p *parser) peekByte() (byte, bool) {
	b, err := p.r.Peek(1)
	if err != nil {
		return 0, false
	}
	return b[0], true
}

// parseRecord parses one CSV record. Returns fields, and ok=false on invalid CSV.
// Returns eof=true if no more input.
func (p *parser) parseRecord() (fields []string, eof bool, ok bool) {
	if p.eof {
		return nil, true, true
	}
	// Check if at EOF
	if _, err := p.r.Peek(1); err != nil {
		p.eof = true
		return nil, true, true
	}

	var cur strings.Builder
	inQuotes := false
	fieldStarted := false
	quotedField := false

	for {
		b, has := p.readByte()
		if !has {
			// End of input
			if inQuotes {
				return nil, false, false
			}
			fields = append(fields, cur.String())
			return fields, true, true
		}

		if inQuotes {
			if b == '"' {
				// Check next byte
				nb, hasNext := p.peekByte()
				if hasNext && nb == '"' {
					p.readByte()
					cur.WriteByte('"')
				} else {
					// Closing quote
					inQuotes = false
					// Next must be comma, newline, or EOF
					if hasNext {
						if nb != ',' && nb != '\n' {
							return nil, false, false
						}
					}
					// else EOF is fine
				}
			} else {
				cur.WriteByte(b)
			}
			continue
		}

		// Not in quotes
		if b == '"' {
			if fieldStarted {
				// Quote inside unquoted field or after content
				return nil, false, false
			}
			inQuotes = true
			quotedField = true
			fieldStarted = true
			continue
		}

		if b == ',' {
			fields = append(fields, cur.String())
			cur.Reset()
			fieldStarted = false
			quotedField = false
			continue
		}

		if b == '\n' {
			fields = append(fields, cur.String())
			return fields, false, true
		}

		// Regular character
		cur.WriteByte(b)
		fieldStarted = true
		_ = quotedField
	}
}

func isSingleEmptyField(fields []string) bool {
	return len(fields) == 1 && fields[0] == ""
}

func validInt(s string) bool {
	if s == "" {
		return false
	}
	i := 0
	if s[0] == '-' {
		i = 1
		if len(s) == 1 {
			return false
		}
	}
	for ; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	return true
}

func main() {
	// Read all input
	data, err := io.ReadAll(os.Stdin)
	if err != nil {
		fmt.Println("ERR")
		return
	}

	// First line: "G V"
	// Find first newline
	nl := strings.IndexByte(string(data), '\n')
	var firstLine string
	var rest []byte
	if nl == -1 {
		firstLine = string(data)
		rest = nil
	} else {
		firstLine = string(data[:nl])
		rest = data[nl+1:]
	}

	parts := strings.Split(firstLine, " ")
	if len(parts) != 2 || parts[0] == "" || parts[1] == "" {
		fmt.Println("ERR")
		return
	}
	gName, vName := parts[0], parts[1]
	if gName == vName {
		fmt.Println("ERR")
		return
	}

	p := &parser{r: bufio.NewReader(strings.NewReader(string(rest)))}

	// Parse header
	header, _, ok := p.parseRecord()
	if !ok {
		fmt.Println("ERR")
		return
	}
	// Skip empty lines before header? Task says first record is header.
	// But a record that is a single empty field is skipped. Apply to header too?
	// "A record that is a single empty field (an empty line) is skipped."
	// So skip empty lines until we get a non-empty record for header.
	for isSingleEmptyField(header) {
		if p.eof {
			fmt.Println("ERR")
			return
		}
		var eof bool
		header, eof, ok = p.parseRecord()
		if !ok {
			fmt.Println("ERR")
			return
		}
		if eof {
			// No header at all
			fmt.Println("ERR")
			return
		}
	}

	// Header names must be distinct and include G and V
	seen := map[string]bool{}
	for _, h := range header {
		if seen[h] {
			fmt.Println("ERR")
			return
		}
		seen[h] = true
	}
	gIdx, vIdx := -1, -1
	for i, h := range header {
		if h == gName {
			gIdx = i
		}
		if h == vName {
			vIdx = i
		}
	}
	if gIdx == -1 || vIdx == -1 {
		fmt.Println("ERR")
		return
	}

	sums := map[string]int64{}
	order := []string{}
	hasData := false

	for {
		rec, eof, ok := p.parseRecord()
		if !ok {
			fmt.Println("ERR")
			return
		}
		if eof {
			break
		}
		if isSingleEmptyField(rec) {
			continue
		}
		if len(rec) != len(header) {
			fmt.Println("ERR")
			return
		}
		v := rec[vIdx]
		if !validInt(v) {
			fmt.Println("ERR")
			return
		}
		n, err := strconv.ParseInt(v, 10, 64)
		if err != nil {
			fmt.Println("ERR")
			return
		}
		g := rec[gIdx]
		if _, exists := sums[g]; !exists {
			order = append(order, g)
		}
		sums[g] += n
		hasData = true
	}

	if !hasData {
		return
	}

	sort.Strings(order)
	var out strings.Builder
	for _, g := range order {
		out.WriteString(g)
		out.WriteByte('\t')
		out.WriteString(strconv.FormatInt(sums[g], 10))
		out.WriteByte('\n')
	}
	os.Stdout.WriteString(out.String())
}
