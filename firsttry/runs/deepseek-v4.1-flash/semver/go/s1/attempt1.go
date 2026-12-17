package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strings"
)

type identifier struct {
	numeric bool
	num     string // normalized numeric string (no leading zeros) if numeric
	str     string // raw string otherwise
}

type version struct {
	line       string
	major      string
	minor      string
	patch      string
	prerelease []identifier
	hasPre     bool
}

func isDigit(c byte) bool { return c >= '0' && c <= '9' }

func isAlnumDash(c byte) bool {
	return isDigit(c) || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '-'
}

// parseNumeric parses a decimal integer with no leading zero (except "0").
func parseNumeric(s string) (string, bool) {
	if len(s) == 0 {
		return "", false
	}
	for i := 0; i < len(s); i++ {
		if !isDigit(s[i]) {
			return "", false
		}
	}
	if len(s) > 1 && s[0] == '0' {
		return "", false
	}
	return s, true
}

// parseIdentifiers parses dot-separated identifiers. If prerelease is true,
// numeric identifiers must not have leading zeros.
func parseIdentifiers(s string, prerelease bool) ([]identifier, bool) {
	if len(s) == 0 {
		return nil, false
	}
	parts := strings.Split(s, ".")
	ids := make([]identifier, 0, len(parts))
	for _, p := range parts {
		if len(p) == 0 {
			return nil, false
		}
		allDigits := true
		for i := 0; i < len(p); i++ {
			if !isAlnumDash(p[i]) {
				return nil, false
			}
			if !isDigit(p[i]) {
				allDigits = false
			}
		}
		if allDigits {
			if prerelease && len(p) > 1 && p[0] == '0' {
				return nil, false
			}
			ids = append(ids, identifier{numeric: true, num: p, str: p})
		} else {
			ids = append(ids, identifier{numeric: false, num: "", str: p})
		}
	}
	return ids, true
}

func parseVersion(line string) (*version, bool) {
	// Split off build metadata.
	mainPart := line
	buildPart := ""
	hasBuild := false
	if idx := strings.IndexByte(line, '+'); idx >= 0 {
		mainPart = line[:idx]
		buildPart = line[idx+1:]
		hasBuild = true
		// There must be exactly one '+' and it must be followed by valid build.
		if strings.IndexByte(buildPart, '+') >= 0 {
			return nil, false
		}
	}

	// Split off prerelease.
	corePart := mainPart
	prePart := ""
	hasPre := false
	if idx := strings.IndexByte(mainPart, '-'); idx >= 0 {
		corePart = mainPart[:idx]
		prePart = mainPart[idx+1:]
		hasPre = true
	}

	// Parse core: MAJOR.MINOR.PATCH
	coreParts := strings.Split(corePart, ".")
	if len(coreParts) != 3 {
		return nil, false
	}
	major, ok := parseNumeric(coreParts[0])
	if !ok {
		return nil, false
	}
	minor, ok := parseNumeric(coreParts[1])
	if !ok {
		return nil, false
	}
	patch, ok := parseNumeric(coreParts[2])
	if !ok {
		return nil, false
	}

	// Validate build if present.
	if hasBuild {
		if _, ok := parseIdentifiers(buildPart, false); !ok {
			return nil, false
		}
	}

	// Validate prerelease if present.
	var pre []identifier
	if hasPre {
		var ok bool
		pre, ok = parseIdentifiers(prePart, true)
		if !ok {
			return nil, false
		}
	}

	return &version{
		line:       line,
		major:      major,
		minor:      minor,
		patch:      patch,
		prerelease: pre,
		hasPre:     hasPre,
	}, true
}

// compareNumericStrings compares two decimal strings without leading zeros.
func compareNumericStrings(a, b string) int {
	if len(a) != len(b) {
		if len(a) < len(b) {
			return -1
		}
		return 1
	}
	if a < b {
		return -1
	} else if a > b {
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

	// Prerelease comparison.
	if !a.hasPre && !b.hasPre {
		return 0
	}
	if !a.hasPre && b.hasPre {
		return 1 // no prerelease is higher
	}
	if a.hasPre && !b.hasPre {
		return -1
	}

	// Both have prerelease.
	n := len(a.prerelease)
	if len(b.prerelease) < n {
		n = len(b.prerelease)
	}
	for i := 0; i < n; i++ {
		ia := a.prerelease[i]
		ib := b.prerelease[i]
		if ia.numeric && ib.numeric {
			if c := compareNumericStrings(ia.num, ib.num); c != 0 {
				return c
			}
		} else if ia.numeric && !ib.numeric {
			return -1
		} else if !ia.numeric && ib.numeric {
			return 1
		} else {
			if ia.str < ib.str {
				return -1
			} else if ia.str > ib.str {
				return 1
			}
		}
	}
	if len(a.prerelease) < len(b.prerelease) {
		return -1
	} else if len(a.prerelease) > len(b.prerelease) {
		return 1
	}
	return 0
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	var valid []*version
	invalid := 0

	for {
		line, err := reader.ReadString('\n')
		if len(line) > 0 {
			// Strip trailing newline and possible carriage return.
			line = strings.TrimSuffix(line, "\n")
			line = strings.TrimSuffix(line, "\r")
			if line != "" {
				if v, ok := parseVersion(line); ok {
					valid = append(valid, v)
				} else {
					invalid++
				}
			}
		}
		if err != nil {
			if err == io.EOF {
				break
			}
			// On unexpected read error, still exit gracefully.
			break
		}
	}

	sort.SliceStable(valid, func(i, j int) bool {
		return compareVersions(valid[i], valid[j]) < 0
	})

	for _, v := range valid {
		fmt.Fprintln(writer, v.line)
	}
	fmt.Fprintf(writer, "invalid %d\n", invalid)
}
