package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

func isValidName(s string) bool {
	if len(s) == 0 {
		return false
	}
	for _, c := range s {
		if !((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-') {
			return false
		}
	}
	return true
}

func main() {
	reader := bufio.NewScanner(os.Stdin)
	var lines []string
	for reader.Scan() {
		lines = append(lines, reader.Text())
	}
	if err := reader.Err(); err != nil {
		fmt.Fprintln(os.Stderr, "Error reading stdin:", err)
		os.Exit(1)
	}

	// Parse config and queries
	configEnd := -1
	for i, line := range lines {
		if line == "---" {
			configEnd = i
			break
		}
	}

	var configLines []string
	var queryLines []string
	if configEnd == -1 {
		configLines = lines
		queryLines = nil
	} else {
		configLines = lines[:configEnd]
		queryLines = lines[configEnd+1:]
	}

	// Parse config
	sections := make(map[string]map[string]string)
	order := make([]string, 0) // to track section order if needed, but not required for output
	currentSection := ""
	hasCurrentSection := false

	for idx, rawLine := range configLines {
		lineNum := idx + 1 // 1-based line number counting every input line in the full input? 
		// Wait: "ERR <n> (n = 1-based line number of that line, counting every input line)"
		// So we need the actual line number in the original input.
		// Since we split at ---, the line numbers for config lines are just idx+1 because config starts at line 1.
		
		trimmed := strings.TrimSpace(rawLine)
		
		// Skip empty or whitespace-only lines
		if trimmed == "" {
			continue
		}
		
		// Comment
		if trimmed[0] == ';' || trimmed[0] == '#' {
			continue
		}
		
		// Section header
		if strings.HasPrefix(trimmed, "[") && strings.HasSuffix(trimmed, "]") {
			namePart := trimmed[1 : len(trimmed)-1]
			name := strings.TrimSpace(namePart)
			if !isValidName(name) {
				fmt.Printf("ERR %d\n", lineNum)
				return
			}
			currentSection = name
			hasCurrentSection = true
			if _, exists := sections[currentSection]; !exists {
				sections[currentSection] = make(map[string]string)
			}
			continue
		}
		
		// Entry: must contain '='
		eqIdx := strings.Index(trimmed, "=")
		if eqIdx == -1 {
			// Not a comment, not empty, not section header, no '=' -> invalid
			fmt.Printf("ERR %d\n", lineNum)
			return
		}
		
		keyPart := strings.TrimSpace(trimmed[:eqIdx])
		valPart := strings.TrimSpace(trimmed[eqIdx+1:])
		
		if !hasCurrentSection {
			// Entry before any section header
			fmt.Printf("ERR %d\n", lineNum)
			return
		}
		
		if !isValidName(keyPart) {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}
		
		sections[currentSection][keyPart] = valPart
	}

	// Process queries
	for _, qline := range queryLines {
		qline = strings.TrimSpace(qline)
		if qline == "" {
			continue
		}
		
		parts := strings.Fields(qline)
		if len(parts) < 2 {
			// Malformed query, but problem says "always well-formed"
			continue
		}
		
		cmd := parts[0]
		switch cmd {
		case "GET":
			if len(parts) != 3 {
				// Well-formed guarantee, so skip
				continue
			}
			sec := parts[1]
			key := parts[2]
			if secMap, ok := sections[sec]; ok {
				if val, ok := secMap[key]; ok {
					fmt.Println(val)
				} else {
					fmt.Println("MISSING")
				}
			} else {
				fmt.Println("MISSING")
			}
		case "KEYS":
			if len(parts) != 2 {
				continue
			}
			sec := parts[1]
			if secMap, ok := sections[sec]; ok {
				keys := make([]string, 0, len(secMap))
				for k := range secMap {
					keys = append(keys, k)
				}
				sort.Strings(keys)
				if len(keys) == 0 {
					fmt.Println("(none)")
				} else {
					fmt.Println(strings.Join(keys, " "))
				}
			} else {
				fmt.Println("MISSING")
			}
		default:
			// Unknown command, ignore per spec (queries are well-formed with known commands)
		}
	}
}
