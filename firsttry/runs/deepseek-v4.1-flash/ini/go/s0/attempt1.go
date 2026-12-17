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

	sections := map[string]map[string]string{}
	sectionOrder := []string{}
	currentSection := ""
	haveSection := false

	lineNum := 0
	configDone := false

	var out strings.Builder

	for scanner.Scan() {
		line := scanner.Text()
		lineNum++

		if !configDone {
			if line == "---" {
				configDone = true
				continue
			}
			trimmed := strings.Trim(line, " \t")
			if trimmed == "" {
				continue
			}
			// comment check: after leading whitespace, first char is ; or #
			leadTrimmed := strings.TrimLeft(line, " \t")
			if len(leadTrimmed) > 0 && (leadTrimmed[0] == ';' || leadTrimmed[0] == '#') {
				continue
			}
			// section header?
			if len(trimmed) >= 2 && trimmed[0] == '[' && trimmed[len(trimmed)-1] == ']' {
				name := strings.Trim(trimmed[1:len(trimmed)-1], " \t")
				if !isValidName(name) {
					fmt.Printf("ERR %d\n", lineNum)
					return
				}
				if _, ok := sections[name]; !ok {
					sections[name] = map[string]string{}
					sectionOrder = append(sectionOrder, name)
				}
				currentSection = name
				haveSection = true
				continue
			}
			// entry?
			eqIdx := strings.IndexByte(trimmed, '=')
			if eqIdx >= 0 {
				if !haveSection {
					fmt.Printf("ERR %d\n", lineNum)
					return
				}
				key := strings.Trim(trimmed[:eqIdx], " \t")
				val := strings.Trim(trimmed[eqIdx+1:], " \t")
				if !isValidName(key) {
					fmt.Printf("ERR %d\n", lineNum)
					return
				}
				sections[currentSection][key] = val
				continue
			}
			// invalid line
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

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
			m, ok := sections[sec]
			if !ok {
				out.WriteString("MISSING\n")
				continue
			}
			v, ok := m[key]
			if !ok {
				out.WriteString("MISSING\n")
			} else {
				out.WriteString(v)
				out.WriteString("\n")
			}
		case "KEYS":
			if len(parts) != 2 {
				continue
			}
			sec := parts[1]
			m, ok := sections[sec]
			if !ok {
				out.WriteString("MISSING\n")
				continue
			}
			if len(m) == 0 {
				out.WriteString("(none)\n")
				continue
			}
			keys := make([]string, 0, len(m))
			for k := range m {
				keys = append(keys, k)
			}
			sort.Strings(keys)
			out.WriteString(strings.Join(keys, " "))
			out.WriteString("\n")
		}
	}

	os.Stdout.WriteString(out.String())
}
