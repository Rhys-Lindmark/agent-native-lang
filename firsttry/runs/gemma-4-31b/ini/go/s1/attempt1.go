package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

func isValidName(s string) bool {
	if s == "" {
		return false
	}
	for _, r := range s {
		if !((r >= 'a' && r <= 'z') || (r >= 'A' && r <= 'Z') || (r >= '0' && r <= '9') || r == '_' || r == '.' || r == '-') {
			return false
		}
	}
	return true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	config := make(map[string]map[string]string)
	var currentSection string
	lineNum := 0
	queryMode := false

	for scanner.Scan() {
		lineNum++
		line := scanner.Text()

		if queryMode {
			parts := strings.Fields(line)
			if len(parts) == 0 {
				continue
			}
			cmd := parts[0]
			if cmd == "GET" && len(parts) == 3 {
				sec, key := parts[1], parts[2]
				if s, ok := config[sec]; ok {
					if val, ok2 := s[key]; ok2 {
						fmt.Println(val)
					} else {
						fmt.Println("MISSING")
					}
				} else {
					fmt.Println("MISSING")
				}
			} else if cmd == "KEYS" && len(parts) == 2 {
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
			continue
		}

		if line == "---" {
			queryMode = true
			continue
		}

		trimmed := strings.TrimSpace(line)
		if trimmed == "" || strings.HasPrefix(trimmed, ";") || strings.HasPrefix(trimmed, "#") {
			continue
		}

		if strings.HasPrefix(trimmed, "[") && strings.HasSuffix(trimmed, "]") {
			name := strings.TrimSpace(trimmed[1 : len(trimmed)-1])
			if !isValidName(name) {
				fmt.Printf("ERR %d\n", lineNum)
				return
			}
			currentSection = name
			if _, ok := config[currentSection]; !ok {
				config[currentSection] = make(map[string]string)
			}
		} else if strings.Contains(trimmed, "=") {
			if currentSection == "" {
				fmt.Printf("ERR %d\n", lineNum)
				return
			}
			parts := strings.SplitN(trimmed, "=", 2)
			key := strings.TrimSpace(parts[0])
			val := strings.TrimSpace(parts[1])
			if !isValidName(key) {
				fmt.Printf("ERR %d\n", lineNum)
				return
			}
			config[currentSection][key] = val
		} else {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}
	}
}
