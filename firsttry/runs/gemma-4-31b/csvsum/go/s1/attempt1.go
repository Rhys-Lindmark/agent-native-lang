package main

import (
	"bufio"
	"encoding/csv"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read the first line for G and V column names
	line, err := reader.ReadString('\n')
	if err != nil && err != io.EOF {
		fmt.Print("ERR")
		return
	}
	if line == "" {
		return
	}

	var gColName, vColName string
	fmt.Sscanf(line, "%s %s", &gColName, &vColName)
	if gColName == "" || vColName == "" {
		fmt.Print("ERR")
		return
	}

	// Configure CSV reader
	// LazyQuotes: false (strict quoting), FieldsPerRecord: 0 (checked manually)
	csvReader := csv.NewReader(reader)
	csvReader.LazyQuotes = false 
	csvReader.ReuseRecord = true

	// Read header
	header, err := csvReader.Read()
	if err != nil {
		if err == io.EOF {
			return
		}
		fmt.Print("ERR")
		return
	}

	gIdx, vIdx := -1, -1
	seenHeaders := make(map[string]bool)
	for i, name := range header {
		if seenHeaders[name] {
			fmt.Print("ERR")
			return
		}
		seenHeaders[name] = true
		if name == gColName {
			gIdx = i
		}
		if name == vColName {
			vIdx = i
		}
	}

	if gIdx == -1 || vIdx == -1 {
		fmt.Print("ERR")
		return
	}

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

		// Skip empty lines (records that are a single empty field)
		if len(record) == 1 && record[0] == "" {
			continue
		}

		// Validate field count
		if len(record) != len(header) {
			fmt.Print("ERR")
			return
		}

		// Parse value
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

	// Sort keys
	keys := make([]string, 0, len(sums))
	for k := range sums {
		keys = append(keys, k)
	}
	sort.Strings(keys)

	// Output
	for _, k := range keys {
		fmt.Printf("%s\t%d\n", k, sums[k])
	}
}
