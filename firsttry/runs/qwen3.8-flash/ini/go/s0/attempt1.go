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
	scanner := bufio.NewScanner(os.Stdin)
	var lines []string
	for scanner.Scan() {
		lines = append(lines, scanner.Text())
	}

	// Find the separator "---"
	sepIndex := -1
	for i, line := range lines {
		if line == "---" {
			sepIndex = i
			break
		}
	}

	configLines := lines
	queryLines := []string{}
	if sepIndex != -1 {
		configLines = lines[:sepIndex]
		queryLines = lines[sepIndex+1:]
	}

	// Parse config
	sections := make(map[string]map[string]string)
	sectionOrder := []string{} // not strictly needed for KEYS since we sort keys, but track sections existence
	currentSection := ""

	for i, rawLine := range configLines {
		lineNum := i + 1
		trimmed := strings.TrimSpace(rawLine)

		// Skip empty or whitespace-only lines
		if trimmed == "" {
			continue
		}

		// Check for comment
		if trimmed[0] == ';' || trimmed[0] == '#' {
			continue
		}

		// Check for section header
		if strings.HasPrefix(trimmed, "[") && strings.HasSuffix(trimmed, "]") {
			name := strings.TrimSpace(trimmed[1 : len(trimmed)-1])
			if !isValidName(name) {
				fmt.Printf("ERR %d\n", lineNum)
				os.Exit(0)
			}
			currentSection = name
			if _, ok := sections[currentSection]; !ok {
				sections[currentSection] = make(map[string]string)
			}
			continue
		}

		// Must be an entry: contains '='
		eqPos := strings.Index(trimmed, "=")
		if eqPos == -1 {
			// Invalid line: not a section, not a comment, not empty, and no '='
			fmt.Printf("ERR %d\n", lineNum)
			os.Exit(0)
		}

		key := strings.TrimSpace(trimmed[:eqPos])
		value := strings.TrimSpace(trimmed[eqPos+1:])

		if !isValidName(key) {
			fmt.Printf("ERR %d\n", lineNum)
			os.Exit(0)
		}

		if currentSection == "" {
			// Entry before any section header
			fmt.Printf("ERR %d\n", lineNum)
			os.Exit(0)
		}

		sections[currentSection][key] = value
	}

	// Process queries
	for _, qline := range queryLines {
		qline = strings.TrimSpace(qline)
		if qline == "" {
			continue
		}
		parts := strings.Fields(qline)
		if len(parts) < 2 {
			continue
		}
		cmd := parts[0]
		switch cmd {
		case "GET":
			if len(parts) != 3 {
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
		}
	}
}
