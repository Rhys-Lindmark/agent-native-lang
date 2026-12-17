package main

import (
	"bufio"
	"encoding/csv"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read the first line for G and V column names
	firstLine, err := reader.ReadString('\n')
	if err != nil && err != io.EOF {
		fmt.Print("ERR")
		return
	}
	firstLine = strings.TrimRight(firstLine, "\r\n")
	parts := strings.Split(firstLine, " ")
	if len(parts) != 2 {
		fmt.Print("ERR")
		return
	}
	groupColName := parts[0]
	valColName := parts[1]

	// Use csv.Reader to handle the CSV parsing rules
	csvReader := csv.NewReader(reader)
	csvReader.ReuseRecord = true
	csvReader.FieldsPerRecord = -1 // We will validate manually

	// Read Header
	header, err := csvReader.Read()
	if err != nil {
		if err == io.EOF {
			return // No CSV data at all
		}
		fmt.Print("ERR")
		return
	}

	// Validate header names are distinct and contain G and V
	gIdx, vIdx := -1, -1
	seenHeaders := make(map[string]bool)
	for i, h := range header {
		if seenHeaders[h] {
			fmt.Print("ERR")
			return
		}
		seenHeaders[h] = true
		if h == groupColName {
			gIdx = i
		}
		if h == valColName {
			vIdx = i
		}
	}
	if gIdx == -1 || vIdx == -1 {
		fmt.Print("ERR")
		return
	}

	numCols := len(header)
	sums := make(map[string]int64)
	hasData := false

	for {
		record, err := csvReader.Read()
		if err == io.EOF {
			break
		}
		if err != nil {
			fmt.Print("ERR")
			return
		}

		// Rule: a record that is a single empty field (empty line) is skipped.
		// csv.Reader might return a slice of length 1 with an empty string for empty lines.
		if len(record) == 1 && record[0] == "" {
			continue
		}

		// Every record must have as many fields as the header
		if len(record) != numCols {
			fmt.Print("ERR")
			return
		}

		// V field must be an integer
		valStr := record[vIdx]
		val, err := strconv.ParseInt(valStr, 10, 64)
		if err != nil {
			fmt.Print("ERR")
			return
		}

		groupVal := record[gIdx]
		sums[groupVal] += val
		hasData = true
	}

	if !hasData {
		return
	}

	// Order lines by group value in ascending byte order
	keys := make([]string, 0, len(sums))
	for k := range sums {
		keys = append(keys, k)
	}
	sort.Strings(keys)

	for _, k := range keys {
		fmt.Printf("%s\t%d\n", k, sums[k])
	}
}

