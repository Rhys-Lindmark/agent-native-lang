package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

func validName(s string) bool {
	if len(s) == 0 {
		return false
	}
	for i := 0; i < len(s); i++ {
		c := s[i]
		if !((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-') {
			return false
		}
	}
	return true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)

	sections := make(map[string]map[string]string)
	var order []string
	currentSection := ""
	hasSection := false
	lineNum := 0
	inQueries := false

	var out strings.Builder

	for scanner.Scan() {
		lineNum++
		line := scanner.Text()

		if !inQueries {
			if line == "---" {
				inQueries = true
				continue
			}

			trimmed := strings.Trim(line, " \t")
			if trimmed == "" {
				continue
			}
			if trimmed[0] == ';' || trimmed[0] == '#' {
				continue
			}

			if trimmed[0] == '[' {
				// section header
				if len(trimmed) >= 2 && trimmed[len(trimmed)-1] == ']' {
					name := strings.Trim(trimmed[1:len(trimmed)-1], " \t")
					if validName(name) {
						if _, ok := sections[name]; !ok {
							sections[name] = make(map[string]string)
							order = append(order, name)
						}
						currentSection = name
						hasSection = true
						continue
					}
				}
				fmt.Fprintf(&out, "ERR %d\n", lineNum)
				fmt.Print(out.String())
				return
			}

			// entry
			idx := strings.Index(trimmed, "=")
			if idx < 0 {
				fmt.Fprintf(&out, "ERR %d\n", lineNum)
				fmt.Print(out.String())
				return
			}
			if !hasSection {
				fmt.Fprintf(&out, "ERR %d\n", lineNum)
				fmt.Print(out.String())
				return
			}
			key := strings.Trim(trimmed[:idx], " \t")
			value := strings.Trim(trimmed[idx+1:], " \t")
			if !validName(key) {
				fmt.Fprintf(&out, "ERR %d\n", lineNum)
				fmt.Print(out.String())
				return
			}
			sections[currentSection][key] = value
		} else {
			// query line
			parts := strings.Split(line, " ")
			if len(parts) == 0 {
				continue
			}
			switch parts[0] {
			case "GET":
				if len(parts) != 3 {
					continue
				}
				sec, key := parts[1], parts[2]
				if m, ok := sections[sec]; ok {
					if v, ok2 := m[key]; ok2 {
						out.WriteString(v)
						out.WriteString("\n")
					} else {
						out.WriteString("MISSING\n")
					}
				} else {
					out.WriteString("MISSING\n")
				}
			case "KEYS":
				if len(parts) != 2 {
					continue
				}
				sec := parts[1]
				if m, ok := sections[sec]; ok {
					if len(m) == 0 {
						out.WriteString("(none)\n")
					} else {
						keys := make([]string, 0, len(m))
						for k := range m {
							keys = append(keys, k)
						}
						sort.Strings(keys)
						out.WriteString(strings.Join(keys, " "))
						out.WriteString("\n")
					}
				} else {
					out.WriteString("MISSING\n")
				}
			}
		}
	}

	fmt.Print(out.String())
}
