package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"sort"
	"strings"
	"unicode"
	"unicode/utf16"
	"unicode/utf8"
)

func main() {
	input, err := io.ReadAll(bufio.NewReader(os.Stdin))
	if err != nil {
		fmt.Println("ERR")
		return
	}

	// Check for invalid characters (raw control characters except whitespace)
	for _, r := range string(input) {
		if r < ' ' && !unicode.IsSpace(r) {
			fmt.Println("ERR")
			return
		}
	}

	// Skip whitespace
	src := strings.TrimSpace(string(input))
	if src == "" {
		fmt.Println("ERR")
		return
	}

	// Parse JSON with strict mode
	dec := json.NewDecoder(strings.NewReader(src))
	dec.DisallowUnknownFields()

	var value any
	if err := dec.Decode(&value); err != nil {
		fmt.Println("ERR")
		return
	}

	// Check for trailing data
	if dec.More() {
		fmt.Println("ERR")
		return
	}

	// Process the value
	output, err := processValue(value, 0)
	if err != nil {
		fmt.Println("ERR")
		return
	}

	fmt.Println(output)
}

func processValue(v any, indent int) (string, error) {
	switch v := v.(type) {
	case nil:
		return "null", nil
	case bool:
		if v {
			return "true", nil
		}
		return "false", nil
	case float64:
		// Check if it's actually an integer
		if float64(int64(v)) == v {
			return fmt.Sprintf("%d", int64(v)), nil
		}
		return fmt.Sprintf("%f", v), nil
	case string:
		return processString(v), nil
	case []any:
		return processArray(v, indent)
	case map[string]any:
		return processObject(v, indent)
	default:
		return "", fmt.Errorf("unknown type")
	}
}

func processString(s string) string {
	var b strings.Builder
	b.WriteByte('"')
	for _, r := range s {
		switch r {
		case '"':
			b.WriteString("\\\"")
		case '\\':
			b.WriteString("\\\\")
		case '\n':
			b.WriteString("\\n")
		case '\t':
			b.WriteString("\\t")
		case '\r':
			b.WriteString("\\r")
		default:
			if r < ' ' || (r >= 0xD800 && r <= 0xDFFF) {
				// Encode as \uXXXX
				b.WriteString(fmt.Sprintf("\\u%04x", r))
			} else {
				b.WriteRune(r)
			}
		}
	}
	b.WriteByte('"')
	return b.String()
}

func processArray(arr []any, indent int) (string, error) {
	if len(arr) == 0 {
		return "[]", nil
	}

	var b strings.Builder
	b.WriteString("[\n")
	for i, v := range arr {
		if i > 0 {
			b.WriteString(",\n")
		}
		b.WriteString(strings.Repeat("  ", indent+1))
		val, err := processValue(v, indent+1)
		if err != nil {
			return "", err
		}
		b.WriteString(val)
	}
	b.WriteString("\n" + strings.Repeat("  ", indent) + "]")
	return b.String(), nil
}

func processObject(obj map[string]any, indent int) (string, error) {
	keys := make([]string, 0, len(obj))
	for k := range obj {
		keys = append(keys, k)
	}
	sort.Slice(keys, func(i, j int) bool {
		// Compare UTF-16 code units
		a := utf16.Encode([]rune(keys[i]))
		b := utf16.Encode([]rune(keys[j]))
		return string(utf16.Decode(a)) < string(utf16.Decode(b))
	})

	if len(keys) == 0 {
		return "{}", nil
	}

	var b strings.Builder
	b.WriteString("{\n")
	for i, k := range keys {
		if i > 0 {
			b.WriteString(",\n")
		}
		b.WriteString(strings.Repeat("  ", indent+1))
		b.WriteString(processString(k))
		b.WriteString(": ")
		val, err := processValue(obj[k], indent+1)
		if err != nil {
			return "", err
		}
		b.WriteString(val)
	}
	b.WriteString("\n" + strings.Repeat("  ", indent) + "}")
	return b.String(), nil
}
