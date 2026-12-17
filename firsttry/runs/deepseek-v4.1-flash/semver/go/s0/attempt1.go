package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

type version struct {
	line       string
	index      int
	major      string
	minor      string
	patch      string
	prerelease []string
	hasPre     bool
}

func isDigits(s string) bool {
	if len(s) == 0 {
		return false
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	return true
}

func validNumeric(s string) bool {
	if !isDigits(s) {
		return false
	}
	if len(s) > 1 && s[0] == '0' {
		return false
	}
	return true
}

func validIdentifier(s string) bool {
	if len(s) == 0 {
		return false
	}
	for i := 0; i < len(s); i++ {
		c := s[i]
		if !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '-') {
			return false
		}
	}
	return true
}

func validPrereleaseIdentifier(s string) bool {
	if !validIdentifier(s) {
		return false
	}
	if isDigits(s) {
		if len(s) > 1 && s[0] == '0' {
			return false
		}
	}
	return true
}

func parseVersion(line string) (*version, bool) {
	// Find build metadata
	buildIdx := strings.IndexByte(line, '+')
	core := line
	if buildIdx >= 0 {
		core = line[:buildIdx]
		build := line[buildIdx+1:]
		if len(build) == 0 {
			return nil, false
		}
		parts := strings.Split(build, ".")
		for _, p := range parts {
			if !validIdentifier(p) {
				return nil, false
			}
		}
	}

	// Find prerelease
	preIdx := strings.IndexByte(core, '-')
	mainPart := core
	var preParts []string
	hasPre := false
	if preIdx >= 0 {
		mainPart = core[:preIdx]
		pre := core[preIdx+1:]
		if len(pre) == 0 {
			return nil, false
		}
		preParts = strings.Split(pre, ".")
		for _, p := range preParts {
			if !validPrereleaseIdentifier(p) {
				return nil, false
			}
		}
		hasPre = true
	}

	// Parse main part
	parts := strings.Split(mainPart, ".")
	if len(parts) != 3 {
		return nil, false
	}
	for _, p := range parts {
		if !validNumeric(p) {
			return nil, false
		}
		if len(p) > 30 {
			return nil, false
		}
	}

	return &version{
		line:       line,
		major:      parts[0],
		minor:      parts[1],
		patch:      parts[2],
		prerelease: preParts,
		hasPre:     hasPre,
	}, true
}

func compareNumericStrings(a, b string) int {
	if len(a) != len(b) {
		if len(a) < len(b) {
			return -1
		}
		return 1
	}
	if a < b {
		return -1
	}
	if a > b {
		return 1
	}
	return 0
}

func comparePrerelease(a, b []string) int {
	n := len(a)
	if len(b) < n {
		n = len(b)
	}
	for i := 0; i < n; i++ {
		x, y := a[i], b[i]
		xNum := isDigits(x)
		yNum := isDigits(y)
		if xNum && yNum {
			c := compareNumericStrings(x, y)
			if c != 0 {
				return c
			}
		} else if xNum {
			return -1
		} else if yNum {
			return 1
		} else {
			if x < y {
				return -1
			}
			if x > y {
				return 1
			}
		}
	}
	if len(a) < len(b) {
		return -1
	}
	if len(a) > len(b) {
		return 1
	}
	return 0
}

func compareVersions(a, b *version) int {
	if c := compareNumericStrings(a.major, b.major); c != 0 {
		return c
	}
	if c := compareNumericStrings(a.minor, b.minor); c != 0 {
		return c
	}
	if c := compareNumericStrings(a.patch, b.patch); c != 0 {
		return c
	}
	if a.hasPre && !b.hasPre {
		return -1
	}
	if !a.hasPre && b.hasPre {
		return 1
	}
	if !a.hasPre && !b.hasPre {
		return 0
	}
	return comparePrerelease(a.prerelease, b.prerelease)
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)

	var valid []*version
	invalid := 0
	idx := 0

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		v, ok := parseVersion(line)
		if !ok {
			invalid++
		} else {
			v.index = idx
			valid = append(valid, v)
		}
		idx++
	}

	sort.SliceStable(valid, func(i, j int) bool {
		return compareVersions(valid[i], valid[j]) < 0
	})

	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for _, v := range valid {
		fmt.Fprintln(out, v.line)
	}
	fmt.Fprintf(out, "invalid %d\n", invalid)
}
