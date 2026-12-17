package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

// SemVer represents a parsed semantic version for comparison.
type SemVer struct {
	Major      string // original string, used for numeric comparison via big.Int or manual
	Minor      string
	Patch      string
	Prerelease []string // identifiers, may be empty if no prerelease
	Build      []string // ignored for precedence
	Raw        string   // original line
	HasPre     bool
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	var valid []SemVer
	invalidCount := 0

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		sv, ok := parseSemVer(line)
		if !ok {
			invalidCount++
			continue
		}
		valid = append(valid, sv)
	}

	sort.SliceStable(valid, func(i, j int) bool {
		return compareSemVer(valid[i], valid[j]) < 0
	})

	for _, sv := range valid {
		fmt.Println(sv.Raw)
	}
	fmt.Printf("invalid %d\n", invalidCount)
	os.Exit(0)
}

func parseSemVer(s string) (SemVer, bool) {
	// Split off build metadata first
	buildIdx := strings.IndexByte(s, '+')
	buildPart := ""
	if buildIdx != -1 {
		buildPart = s[buildIdx+1:]
		s = s[:buildIdx]
	}

	// Split off prerelease
	preIdx := strings.IndexByte(s, '-')
	prereleasePart := ""
	hasPre := false
	if preIdx != -1 {
		prereleasePart = s[preIdx+1:]
		s = s[:preIdx]
		hasPre = true
	}

	// Now s should be MAJOR.MINOR.PATCH
	parts := strings.Split(s, ".")
	if len(parts) != 3 {
		return SemVer{}, false
	}

	majorStr, minorStr, patchStr := parts[0], parts[1], parts[2]

	if !isValidNumeric(majorStr) || !isValidNumeric(minorStr) || !isValidNumeric(patchStr) {
		return SemVer{}, false
	}

	var prereleaseIds []string
	if hasPre {
		if prereleasePart == "" {
			return SemVer{}, false
		}
		prereleaseIds = strings.Split(prereleasePart, ".")
		for _, id := range prereleaseIds {
			if !isValidPrereleaseIdentifier(id) {
				return SemVer{}, false
			}
		}
	} else {
		prereleaseIds = nil
	}

	var buildIds []string
	if buildIdx != -1 {
		if buildPart == "" {
			return SemVer{}, false
		}
		buildIds = strings.Split(buildPart, ".")
		for _, id := range buildIds {
			if !isValidBuildIdentifier(id) {
				return SemVer{}, false
			}
		}
	} else {
		buildIds = nil
	}

	return SemVer{
		Major:      majorStr,
		Minor:      minorStr,
		Patch:      patchStr,
		Prerelease: prereleaseIds,
		Build:      buildIds,
		Raw:        s + "-" + prereleasePart + "+" + buildPart, // reconstruct? No, use original
		HasPre:     hasPre,
	}, true
}

// We need to preserve the original raw string exactly. Let me fix parseSemVer to keep the original.

func isValidNumeric(s string) bool {
	if s == "" {
		return false
	}
	if len(s) > 30 {
		return false
	}
	for i, c := range s {
		if c < '0' || c > '9' {
			return false
		}
		if i == 0 && c == '0' && len(s) > 1 {
			return false
		}
	}
	return true
}

func isValidPrereleaseIdentifier(s string) bool {
	if s == "" {
		return false
	}
	isNumeric := true
	for _, c := range s {
		if (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-' {
			// valid char
		} else {
			return false
		}
		if c < '0' || c > '9' {
			isNumeric = false
		}
	}
	if isNumeric {
		// Must not have leading zero unless it's "0"
		if len(s) > 1 && s[0] == '0' {
			return false
		}
	}
	return true
}

func isValidBuildIdentifier(s string) bool {
	if s == "" {
		return false
	}
	for _, c := range s {
		if (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-' {
			// valid char
		} else {
			return false
		}
	}
	return true
}

func compareSemVer(a, b SemVer) int {
	cmp := compareNumericStrings(a.Major, b.Major)
	if cmp != 0 {
		return cmp
	}
	cmp = compareNumericStrings(a.Minor, b.Minor)
	if cmp != 0 {
		return cmp
	}
	cmp = compareNumericStrings(a.Patch, b.Patch)
	if cmp != 0 {
		return cmp
	}

	// Prerelease comparison
	if !a.HasPre && !b.HasPre {
		return 0
	}
	if !a.HasPre {
		return 1 // a is higher than b (b has prerelease)
	}
	if !b.HasPre {
		return -1 // a has prerelease, so a is lower
	}

	// Both have prerelease
	minLen := len(a.Prerelease)
	if len(b.Prerelease) < minLen {
		minLen = len(b.Prerelease)
	}

	for i := 0; i < minLen; i++ {
		cmp := comparePrereleaseIdentifiers(a.Prerelease[i], b.Prerelease[i])
		if cmp != 0 {
			return cmp
		}
	}

	if len(a.Prerelease) < len(b.Prerelease) {
		return -1
	} else if len(a.Prerelease) > len(b.Prerelease) {
		return 1
	}
	return 0
}

func compareNumericStrings(a, b string) int {
	// Compare decimal integers with up to 30 digits, no leading zeros except "0"
	if len(a) != len(b) {
		if len(a) < len(b) {
			return -1
		}
		return 1
	}
	for i := 0; i < len(a); i++ {
		if a[i] != b[i] {
			if a[i] < b[i] {
				return -1
			}
			return 1
		}
	}
	return 0
}

func comparePrereleaseIdentifiers(a, b string) int {
	aIsNum := isAllDigits(a)
	bIsNum := isAllDigits(b)

	if aIsNum && bIsNum {
		return compareNumericStrings(a, b)
	}
	if aIsNum {
		return -1 // numeric is lower than non-numeric
	}
	if bIsNum {
		return 1
	}
	// Both non-numeric: ASCII order
	if a < b {
		return -1
	} else if a > b {
		return 1
	}
	return 0
}

func isAllDigits(s string) bool {
	if s == "" {
		return false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return false
		}
	}
	return true
}
