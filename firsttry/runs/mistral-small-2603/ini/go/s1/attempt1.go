package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

func main() {
	config := make(map[string]map[string]string)
	currentSection := ""
	scanner := bufio.NewScanner(os.Stdin)
	lineNum := 0
	hasSeparator := false

	for scanner.Scan() {
		line := scanner.Text()
		lineNum++

		// Check for separator line
		if line == "---" {
			hasSeparator = true
			break
		}

		// Trim whitespace
		trimmed := strings.TrimSpace(line)
		if trimmed == "" {
			continue // empty line
		}

		// Check for comment
		if strings.HasPrefix(trimmed, ";") || strings.HasPrefix(trimmed, "#") {
			continue
		}

		// Check for section header
		if strings.HasPrefix(trimmed, "[") && strings.HasSuffix(trimmed, "]") {
			sectionName := strings.TrimSpace(trimmed[1 : len(trimmed)-1])
			if !isValidName(sectionName) {
				fmt.Printf("ERR %d\n", lineNum)
				return
			}
			if _, exists := config[sectionName]; !exists {
				config[sectionName] = make(map[string]string)
			}
			currentSection = sectionName
			continue
		}

		// Check for entry
		if !hasSeparator && currentSection == "" {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

		eqIndex := strings.Index(trimmed, "=")
		if eqIndex == -1 {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

		key := strings.TrimSpace(trimmed[:eqIndex])
		value := strings.TrimSpace(trimmed[eqIndex+1:])

		if !isValidName(key) {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

		config[currentSection][key] = value
	}

	if err := scanner.Err(); err != nil {
		return
	}

	// Process queries if separator was found
	if hasSeparator {
		for scanner.Scan() {
			line := scanner.Text()
			lineNum++
			parts := strings.Split(line, " ")
			if len(parts) == 0 {
				continue
			}

			switch parts[0] {
			case "GET":
				if len(parts) != 3 {
					continue // malformed query (but spec says always well-formed)
				}
				section := parts[1]
				key := parts[2]
				if _, exists := config[section]; !exists {
					fmt.Println("MISSING")
				} else if val, exists := config[section][key]; exists {
					fmt.Println(val)
				} else {
					fmt.Println("MISSING")
				}
			case "KEYS":
				if len(parts) != 2 {
					continue // malformed query
				}
				section := parts[1]
				if _, exists := config[section]; !exists {
					fmt.Println("MISSING")
				} else {
					keys := make([]string, 0, len(config[section]))
					for k := range config[section] {
						keys = append(keys, k)
					}
					sort.Strings(keys)
					if len(keys) == 0 {
						fmt.Println("(none)")
					} else {
						fmt.Println(strings.Join(keys, " "))
					}
				}
			}
		}
	}
}

func isValidName(name string) bool {
	if name == "" {
		return false
	}
	for _, c := range name {
		if !((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-') {
			return false
		}
	}
	return true
}
