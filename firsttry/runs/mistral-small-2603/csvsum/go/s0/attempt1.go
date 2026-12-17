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
	first, err := rd.ReadString('\n')
	if err != nil && err != io.EOF {
		return err
	}
	first = strings.TrimSuffix(first, "\n")
	parts := strings.SplitN(first, " ", 2)
	if len(parts) != 2 {
		return fmt.Errorf("invalid header")
	}
	groupCol := parts[0]
	valueCol := parts[1]
	if groupCol == "" || valueCol == "" || groupCol == valueCol {
		return fmt.Errorf("invalid header")
	}

	header, err := readHeader(rd)
	if err != nil {
		return err
	}
	if len(header) < 2 {
		return fmt.Errorf("invalid header")
	}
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

	groups := make(map[string]int64)
	for {
		line, err := rd.ReadString('\n')
		if err == io.EOF {
			break
		}
		if err != nil {
			return err
		}
		if line == "\n" || line == "" {
			continue
		}
		line = strings.TrimSuffix(line, "\n")
		fields, err := parseCSVLine(line)
		if err != nil {
			return err
		}
		if len(fields) != len(header) {
			return fmt.Errorf("invalid record")
		}
		group := fields[groupIdx]
		if group == "" {
			continue
		}
		vstr := fields[valueIdx]
		if vstr == "" {
			return fmt.Errorf("invalid value")
		}
		v, err := strconv.ParseInt(vstr, 10, 64)
		if err != nil {
			return fmt.Errorf("invalid value")
		}
		groups[group] += v
	}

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

func readHeader(rd *bufio.Reader) ([]string, error) {
	line, err := rd.ReadString('\n')
	if err != nil && err != io.EOF {
		return nil, err
	}
	line = strings.TrimSuffix(line, "\n")
	if line == "" && err == io.EOF {
		return nil, fmt.Errorf("invalid header")
	}
	if line == "" {
		return nil, fmt.Errorf("invalid header")
	}
	fields, err := parseCSVLine(line)
	if err != nil {
		return nil, err
	}
	if len(fields) == 0 {
		return nil, fmt.Errorf("invalid header")
	}
	for i := range fields {
		if fields[i] == "" {
			return nil, fmt.Errorf("invalid header")
		}
	}
	return fields, nil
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
				return nil, fmt.Errorf("invalid quote")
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
