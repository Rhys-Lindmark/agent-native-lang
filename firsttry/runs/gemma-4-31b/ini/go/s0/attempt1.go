package main

import (
	"bufio"
	"fmt"
	"os"
	"regexp"
	"sort"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	
	// config: section -> key -> value
	config := make(map[string]map[string]string)
	var currentSection string
	
	lineNum := 0
	parsingConfig := true
	
	// Regex for valid names: A-Z, a-z, 0-9, _, ., -
	nameRegex := regexp.MustCompile(`^[A-Za-z0-9_.-]+$`)

	for scanner.Scan() {
		lineNum++
		line := scanner.Text()

		if parsingConfig {
			// Check for separator
			if line == "---" {
				parsingConfig = false
				continue
			}

			trimmed := strings.TrimSpace(line)
			if trimmed == "" {
				continue
			}
			if trimmed[0] == ';' || trimmed[0] == '#' {
				continue
			}

			if strings.HasPrefix(trimmed, "[") && strings.HasSuffix(trimmed, "]") {
				// Section header
				sectionName := strings.TrimSpace(trimmed[1 : len(trimmed)-1])
				if sectionName == "" || !nameRegex.MatchString(sectionName) {
					fmt.Printf("ERR %d\n", lineNum)
					return
				}
				currentSection = sectionName
				if _, ok := config[currentSection]; !ok {
					config[currentSection] = make(map[string]string)
				}
			} else if strings.Contains(trimmed, "=") {
				// Entry
				if currentSection == "" {
					fmt.Printf("ERR %d\n", lineNum)
					return
				}
				parts := strings.SplitN(trimmed, "=", 2)
				key := strings.TrimSpace(parts[0])
				val := strings.TrimSpace(parts[1])
				
				if key == "" || !nameRegex.MatchString(key) {
					fmt.Printf("ERR %d\n", lineNum)
					return
				}
				config[currentSection][key] = val
			} else {
				// Invalid line
				fmt.Printf("ERR %d\n", lineNum)
				return
			}
		} else {
			// Query processing
			parts := strings.Fields(line)
			if len(parts) == 0 {
				continue
			}

			switch parts[0] {
			case "GET":
				if len(parts) < 3 {
					continue
				}
				sec, key := parts[1], parts[2]
				if s, ok := config[sec]; ok {
					if v, ok2 := s[key]; ok2 {
						fmt.Println(v)
					} else {
						fmt.Println("MISSING")
					}
				} else {
					fmt.Println("MISSING")
				}
			case "KEYS":
				if len(parts) < 2 {
					continue
				}
				sec := parts[1]
				if s, ok := config[sec]; ok {
					if len(s) == 0 {
						fmt.Println("(none)")
					} else {
						keys := make([]string, 0, len(s))
						for k := range s {
							keys = append(keys, k)
						}
						sort.Strings(keys)
						fmt.Println(strings.Join(keys, " "))
					}
				} else {
					fmt.Println("MISSING")
				}
			}
		}
	}
}
