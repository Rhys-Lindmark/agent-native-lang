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
	if err := run(); err != nil {
		fmt.Fprintln(os.Stdout, "ERR")
		os.Exit(0)
	}
}

func run() error {
	rd := bufio.NewReader(os.Stdin)

	// Read the first line which contains G and V column names
	firstLine, err := rd.ReadString('\n')
	if err != nil && err != io.EOF {
		return err
	}
	firstLine = strings.TrimSuffix(firstLine, "\n")
	parts := strings.SplitN(firstLine, " ", 2)
	if len(parts) != 2 {
		return fmt.Errorf("invalid header")
	}
	groupCol := parts[0]
	valueCol := parts[1]
	if groupCol == "" || valueCol == "" || groupCol == valueCol {
		return fmt.Errorf("invalid header")
	}

	// Read the CSV header line
	headerLine, err := rd.ReadString('\n')
	if err != nil && err != io.EOF {
		return err
	}
	headerLine = strings.TrimSuffix(headerLine, "\n")
	header, err := parseCSVLine(headerLine)
	if err != nil {
		return err
	}
	if len(header) < 2 {
		return fmt.Errorf("invalid header")
	}

	// Find column indices
	groupIdx := -1
	valueIdx := -1
	for i, h := range header {
		if h == groupCol {
			groupIdx = i
		}
		if h == valueCol {
			valueIdx = i
		}
	}
	if groupIdx == -1 || valueIdx == -1 {
		return fmt.Errorf("invalid header")
	}

	// Process data records
	groups := make(map[string]int64)
	for {
		line, err := rd.ReadString('\n')
		if err == io.EOF {
			break
		}
		if err != nil {
			return err
		}
		line = strings.TrimSuffix(line, "\n")
		if line == "" {
			continue
		}
		fields, err := parseCSVLine(line)
		if err != nil {
			return err
		}
		if len(fields) != len(header) {
			return fmt.Errorf("invalid record")
		}
		group := fields[groupIdx]
		vstr := fields[valueIdx]
		v, err := strconv.ParseInt(vstr, 10, 64)
		if err != nil {
			return fmt.Errorf("invalid value")
		}
		groups[group] += v
	}

	// Output results sorted by group value
	var groupsSorted []string
	for g := range groups {
		groupsSorted = append(groupsSorted, g)
	}
	for i := 0; i < len(groupsSorted); i++ {
		for j := i + 1; j < len(groupsSorted); j++ {
			if groupsSorted[i] > groupsSorted[j] {
				groupsSorted[i], groupsSorted[j] = groupsSorted[j], groupsSorted[i]
			}
		}
	}

	for _, g := range groupsSorted {
		fmt.Printf("%s\t%d\n", g, groups[g])
	}
	return nil
}

func parseCSVLine(line string) ([]string, error) {
	var fields []string
	var buf bytes.Buffer
	inQuote := false
	i := 0
	for i < len(line) {
		c := line[i]
		if inQuote {
			if c == '"' {
				if i+1 < len(line) && line[i+1] == '"' {
					buf.WriteByte('"')
					i += 2
					continue
				}
				inQuote = false
				i++
				if i < len(line) && line[i] == ',' {
					i++
				} else if i < len(line) && line[i] == '\n' {
					i++
				} else if i == len(line) {
					// end of line after closing quote
				} else {
					return nil, fmt.Errorf("invalid quote")
				}
				fields = append(fields, buf.String())
				buf.Reset()
			} else {
				buf.WriteByte(c)
				i++
			}
		} else {
			if c == '"' {
				inQuote = true
				i++
				continue
			}
			if c == ',' {
				fields = append(fields, buf.String())
				buf.Reset()
				i++
			} else {
				buf.WriteByte(c)
				i++
			}
		}
	}
	if inQuote {
		return nil, fmt.Errorf("invalid quote")
	}
	if buf.Len() > 0 {
		fields = append(fields, buf.String())
	}
	return fields, nil
}
