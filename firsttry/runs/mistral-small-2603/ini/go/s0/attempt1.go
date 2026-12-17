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
	var currentSection string
	lineNo := 0
	hasError := false

	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		lineNo++
		line := scanner.Text()

		// Check for section separator
		if line == "---" {
			break
		}

		trimmed := strings.TrimSpace(line)
		if trimmed == "" {
			continue // skip empty or whitespace-only lines
		}

		// Check for comments
		if trimmed[0] == ';' || trimmed[0] == '#' {
			continue
		}

		// Check for section header
		if strings.HasPrefix(trimmed, "[") && strings.HasSuffix(trimmed, "]") {
			sectionName := strings.TrimSpace(trimmed[1 : len(trimmed)-1])
			if sectionName == "" {
				fmt.Printf("ERR %d\n", lineNo)
				hasError = true
				break
			}
			if !isValidName(sectionName) {
				fmt.Printf("ERR %d\n", lineNo)
				hasError = true
				break
			}
			currentSection = sectionName
			if _, exists := config[currentSection]; !exists {
				config[currentSection] = make(map[string]string)
			}
			continue
		}

		// Check for entry
		if !hasError && currentSection == "" {
			fmt.Printf("ERR %d\n", lineNo)
			hasError = true
			break
		}

		eqIdx := strings.Index(trimmed, "=")
		if eqIdx == -1 {
			fmt.Printf("ERR %d\n", lineNo)
			hasError = true
			break
		}

		key := strings.TrimSpace(trimmed[:eqIdx])
		value := strings.TrimSpace(trimmed[eqIdx+1:])

		if !isValidName(key) {
			fmt.Printf("ERR %d\n", lineNo)
			hasError = true
			break
		}

		config[currentSection][key] = value
	}

	if err := scanner.Err(); err != nil {
		fmt.Printf("ERR %d\n", lineNo)
		hasError = true
	}

	if hasError {
		os.Exit(0)
	}

	// Process queries
	for scanner.Scan() {
		line := scanner.Text()
		trimmed := strings.TrimSpace(line)
		if trimmed == "" {
			continue
		}

		parts := strings.Split(trimmed, " ")
		if len(parts) < 2 {
			continue // malformed query (shouldn't happen per spec)
		}

		cmd := parts[0]
		switch cmd {
		case "GET":
			if len(parts) != 3 {
				continue // malformed query
			}
			section := parts[1]
			key := parts[2]
			if sec, ok := config[section]; ok {
				if val, ok := sec[key]; ok {
					fmt.Println(val)
				} else {
					fmt.Println("MISSING")
				}
			} else {
				fmt.Println("MISSING")
			}
		case "KEYS":
			if len(parts) != 2 {
				continue // malformed query
			}
			section := parts[1]
			if sec, ok := config[section]; ok {
				keys := make([]string, 0, len(sec))
				for k := range sec {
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

func isValidName(name string) bool {
	if len(name) == 0 {
		return false
	}
	for _, c := range name {
		if !((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-') {
			return false
		}
	}
	return true
}
