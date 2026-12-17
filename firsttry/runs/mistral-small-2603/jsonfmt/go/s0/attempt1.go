package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"strings"
	"unicode"
)

type jsonValue struct {
	raw     string
	parsed  any
	isValid bool
}

func main() {
	input, err := io.ReadAll(bufio.NewReader(os.Stdin))
	if err != nil {
		printErr()
		return
	}

	// Trim whitespace
	inputStr := strings.TrimSpace(string(input))
	if inputStr == "" {
		printErr()
		return
	}

	// Parse the JSON value
	dec := json.NewDecoder(strings.NewReader(inputStr))
	dec.DisallowUnknownFields()
	var parsed any
	if err := dec.Decode(&parsed); err != nil {
		printErr()
		return
	}

	// Check for trailing data
	var buf strings.Builder
	if err := json.NewEncoder(&buf).Encode(parsed); err != nil {
		printErr()
		return
	}
	encoded := strings.TrimSpace(buf.String())
	if encoded != inputStr {
		printErr()
		return
	}

	// Process the value
	jv := processValue(parsed, inputStr)
	if !jv.isValid {
		printErr()
		return
	}

	// Print canonical form
	printValue(jv, 0)
	fmt.Println()
}

func printErr() {
	fmt.Println("ERR")
}

func processValue(v any, raw string) jsonValue {
	switch val := v.(type) {
	case float64, string, bool, nil:
		return jsonValue{raw: raw, parsed: val, isValid: true}
	case map[string]any:
		// Check for duplicate keys by re-encoding
		var buf strings.Builder
		enc := json.NewEncoder(&buf)
		enc.SetEscapeHTML(false)
		if err := enc.Encode(val); err != nil {
			return jsonValue{isValid: false}
		}
		encoded := strings.TrimSpace(buf.String())
		if encoded != raw {
			return jsonValue{isValid: false}
		}
		return jsonValue{raw: raw, parsed: val, isValid: true}
	case []any:
		// Check array validity by re-encoding
		var buf strings.Builder
		enc := json.NewEncoder(&buf)
		enc.SetEscapeHTML(false)
		if err := enc.Encode(val); err != nil {
			return jsonValue{isValid: false}
		}
		encoded := strings.TrimSpace(buf.String())
		if encoded != raw {
			return jsonValue{isValid: false}
		}
		return jsonValue{raw: raw, parsed: val, isValid: true}
	default:
		return jsonValue{isValid: false}
	}
}

func printValue(jv jsonValue, indent int) {
	switch v := jv.parsed.(type) {
	case nil:
		fmt.Print("null")
	case bool:
		fmt.Print(strconv.FormatBool(v))
	case float64:
		fmt.Print(jv.raw)
	case string:
		printString(v)
	case map[string]any:
		printObject(v, indent)
	case []any:
		printArray(v, indent)
	}
}

func printString(s string) {
	fmt.Print(`"`)
	for _, r := range s {
		switch r {
		case '"':
			fmt.Print(`\"`)
		case '\\':
			fmt.Print(`\\`)
		case '\n':
			fmt.Print(`\n`)
		case '\t':
			fmt.Print(`\t`)
		case '\r':
			fmt.Print(`\r`)
		default:
			if r < ' ' || (r >= 0xD800 && r <= 0xDFFF) {
				fmt.Printf("\\u%04x", r)
			} else {
				fmt.Printf("%c", r)
			}
		}
	}
	fmt.Print(`"`)
}

func printObject(m map[string]any, indent int) {
	if len(m) == 0 {
		fmt.Print("{}")
		return
	}

	fmt.Println("{")
	keys := make([]string, 0, len(m))
	for k := range m {
		keys = append(keys, k)
	}
	sort.Slice(keys, func(i, j int) bool {
		return compareUTF16(keys[i], keys[j]) < 0
	})

	newIndent := indent + 2
	for i, k := range keys {
		fmt.Printf("%s\"%s\": ", strings.Repeat(" ", newIndent), k)
		printValue(processValue(m[k], ""), newIndent)
		if i < len(keys)-1 {
			fmt.Println(",")
		} else {
			fmt.Println()
		}
	}

	fmt.Printf("%s}", strings.Repeat(" ", indent))
}

func printArray(a []any, indent int) {
	if len(a) == 0 {
		fmt.Print("[]")
		return
	}

	fmt.Println("[")
	newIndent := indent + 2
	for i, v := range a {
		fmt.Printf("%s", strings.Repeat(" ", newIndent))
		printValue(processValue(v, ""), newIndent)
		if i < len(a)-1 {
			fmt.Println(",")
		} else {
			fmt.Println()
		}
	}

	fmt.Printf("%s]", strings.Repeat(" ", indent))
}

func compareUTF16(s1, s2 string) int {
	for i := 0; i < len(s1) && i < len(s2); i++ {
		r1, r2 := rune(s1[i]), rune(s2[i])
		if r1 != r2 {
			return int(r1) - int(r2)
		}
	}
	return len(s1) - len(s2)
}
