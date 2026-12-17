package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
)

// Version represents a parsed semantic version with its original string and index for stable sorting.
type Version struct {
	Major      []byte // raw digits, no leading zero unless "0"
	Minor      []byte
	Patch      []byte
	PreRelease []string // identifiers, may be empty if no prerelease
	HasBuild   bool     // build metadata exists but ignored in precedence
	Original   string
	InputIndex int
}

func parseVersion(line string) (*Version, bool) {
	if line == "" {
		return nil, false
	}

	// Check for invalid characters early: only [0-9A-Za-z.-+] allowed
	for _, c := range line {
		if !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '.' || c == '-' || c == '+') {
			return nil, false
		}
	}

	// Split off build metadata first
	var preReleaseStr string
	var hasBuild bool
	buildIdx := strings.IndexByte(line, '+')
	if buildIdx != -1 {
		hasBuild = true
		basePart := line[:buildIdx]
		buildPart := line[buildIdx+1:]
		if buildPart == "" {
			return nil, false
		}
		if !isValidIdentifiers(buildPart, true) {
			return nil, false
		}
		line = basePart
	} else {
		// No build, check for prerelease
		preIdx := strings.IndexByte(line, '-')
		if preIdx != -1 {
			preReleaseStr = line[preIdx+1:]
			line = line[:preIdx]
			if preReleaseStr == "" {
				return nil, false
			}
			if !isValidIdentifiers(preReleaseStr, false) {
				return nil, false
			}
		}
	}

	// Now line should be MAJOR.MINOR.PATCH
	parts := strings.Split(line, ".")
	if len(parts) != 3 {
		return nil, false
	}

	major, minor, patch := parts[0], parts[1], parts[2]

	if !isValidNumeric(major) || !isValidNumeric(minor) || !isValidNumeric(patch) {
		return nil, false
	}

	v := &Version{
		Major:    []byte(major),
		Minor:    []byte(minor),
		Patch:    []byte(patch),
		HasBuild: hasBuild,
		Original: line + func() string {
			if buildIdx != -1 {
				// We need to reconstruct the original properly... actually let's just store original from caller
				return ""
			}
			return ""
		}(),
	}

	// Re-parse original for storage since we modified line
	// Actually simpler: pass original line through
	return v, true
}

func isValidNumeric(s string) bool {
	if s == "" {
		return false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return false
		}
	}
	if len(s) > 1 && s[0] == '0' {
		return false
	}
	return true
}

func isValidIdentifiers(s string, allowLeadingZero bool) bool {
	ids := strings.Split(s, ".")
	if len(ids) == 0 {
		return false
	}
	for _, id := range ids {
		if id == "" {
			return false
		}
		for _, c := range id {
			if !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '-') {
				return false
			}
		}
		if !allowLeadingZero {
			// For prerelease: numeric identifiers must not have leading zeros
			isNumeric := true
			for _, c := range id {
				if c < '0' || c > '9' {
					isNumeric = false
					break
				}
			}
			if isNumeric && len(id) > 1 && id[0] == '0' {
				return false
			}
		}
	}
	return true
}

func compareVersions(a, b *Version) int {
	// Compare major, minor, patch numerically
	cmp := compareNumericBytes(a.Major, b.Major)
	if cmp != 0 {
		return cmp
	}
	cmp = compareNumericBytes(a.Minor, b.Minor)
	if cmp != 0 {
		return cmp
	}
	cmp = compareNumericBytes(a.Patch, b.Patch)
	if cmp != 0 {
		return cmp
	}

	// If both have no prerelease, they are equal in precedence
	// A version with prerelease is lower than one without
	aHasPre := len(a.PreRelease) > 0
	bHasPre := len(b.PreRelease) > 0

	if !aHasPre && !bHasPre {
		return 0
	}
	if !aHasPre && bHasPre {
		return 1 // a > b because a has no prerelease
	}
	if aHasPre && !bHasPre {
		return -1 // a < b because a has prerelease
	}

	// Both have prerelease, compare identifier by identifier
	minLen := len(a.PreRelease)
	if len(b.PreRelease) < minLen {
		minLen = len(b.PreRelease)
	}

	for i := 0; i < minLen; i++ {
		cmp := compareIdentifier(a.PreRelease[i], b.PreRelease[i])
		if cmp != 0 {
			return cmp
		}
	}

	// All shared identifiers equal, fewer identifiers is lower
	if len(a.PreRelease) < len(b.PreRelease) {
		return -1
	}
	if len(a.PreRelease) > len(b.PreRelease) {
		return 1
	}
	return 0
}

func compareNumericBytes(a, b []byte) int {
	// Compare as decimal integers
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

func compareIdentifier(a, b string) int {
	aNum := isAllDigits(a)
	bNum := isAllDigits(b)

	if aNum && bNum {
		return compareNumericStrings(a, b)
	}
	if aNum {
		return -1 // numeric < non-numeric
	}
	if bNum {
		return 1
	}
	// Both non-numeric, compare ASCII order
	if a < b {
		return -1
	}
	if a > b {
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

func compareNumericStrings(a, b string) int {
	// Both are valid numbers without leading zeros (for prerelease) or possibly with (but we already validated)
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

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	var versions []*Version
	var invalidCount int
	inputIndex := 0

	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}

		v, ok := parseVersionWithOriginal(line)
		if !ok {
			invalidCount++
			continue
		}
		v.InputIndex = inputIndex
		inputIndex++
		versions = append(versions, v)
	}

	sort.SliceStable(versions, func(i, j int) bool {
		return compareVersions(versions[i], versions[j]) < 0
	})

	for _, v := range versions {
		fmt.Println(v.Original)
	}
	fmt.Printf("invalid %d\n", invalidCount)
}

func parseVersionWithOriginal(original string) (*Version, bool) {
	if original == "" {
		return nil, false
	}

	// Check for invalid characters early: only [0-9A-Za-z.-+] allowed
	for _, c := range original {
		if !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '.' || c == '-' || c == '+') {
			return nil, false
		}
	}

	line := original
	var preReleaseStr string
	var hasBuild bool
	var buildPart string

	buildIdx := strings.IndexByte(line, '+')
	if buildIdx != -1 {
		hasBuild = true
		basePart := line[:buildIdx]
		buildPart = line[buildIdx+1:]
		if buildPart == "" {
			return nil, false
		}
		if !isValidIdentifiers(buildPart, true) {
			return nil, false
		}
		line = basePart
	} else {
		// No build, check for prerelease
		preIdx := strings.IndexByte(line, '-')
		if preIdx != -1 {
			preReleaseStr = line[preIdx+1:]
			line = line[:preIdx]
			if preReleaseStr == "" {
				return nil, false
			}
			if !isValidIdentifiers(preReleaseStr, false) {
				return nil, false
			}
		}
	}

	// Now line should be MAJOR.MINOR.PATCH
	parts := strings.Split(line, ".")
	if len(parts) != 3 {
		return nil, false
	}

	major, minor, patch := parts[0], parts[1], parts[2]

	if !isValidNumeric(major) || !isValidNumeric(minor) || !isValidNumeric(patch) {
		return nil, false
	}

	var preIds []string
	if preReleaseStr != "" {
		preIds = strings.Split(preReleaseStr, ".")
	}

	v := &Version{
		Major:      []byte(major),
		Minor:      []byte(minor),
		Patch:      []byte(patch),
		PreRelease: preIds,
		HasBuild:   hasBuild,
		Original:   original,
	}

	return v, true
}
