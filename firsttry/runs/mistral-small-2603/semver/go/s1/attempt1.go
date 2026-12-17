package main

import (
	"bufio"
	"fmt"
	"os"
	"regexp"
	"sort"
	"strconv"
	"strings"
)

type Version struct {
	raw         string
	major       int64
	minor       int64
	patch       int64
	prerelease  []string
	hasPre      bool
	build       string
	originalIdx int // to maintain input order for equal versions
}

func parseVersion(s string, idx int) (*Version, error) {
	// Split into core, pre, and build parts
	preIdx := strings.Index(s, "-")
	buildIdx := strings.Index(s, "+")

	var core, pre, build string
	if preIdx == -1 && buildIdx == -1 {
		core = s
	} else if preIdx == -1 {
		core = s[:buildIdx]
		build = s[buildIdx+1:]
	} else if buildIdx == -1 {
		core = s[:preIdx]
		pre = s[preIdx+1:]
	} else {
		if preIdx < buildIdx {
			core = s[:preIdx]
			pre = s[preIdx+1 : buildIdx]
			build = s[buildIdx+1:]
		} else {
			core = s[:buildIdx]
			build = s[buildIdx+1 : preIdx]
			pre = s[preIdx+1:]
		}
	}

	// Parse core version
	parts := strings.Split(core, ".")
	if len(parts) != 3 {
		return nil, fmt.Errorf("invalid core version")
	}

	major, err := parseNonNegativeInt(parts[0])
	if err != nil {
		return nil, err
	}
	minor, err := parseNonNegativeInt(parts[1])
	if err != nil {
		return nil, err
	}
	patch, err := parseNonNegativeInt(parts[2])
	if err != nil {
		return nil, err
	}

	// Parse prerelease if present
	var prerelease []string
	hasPre := false
	if pre != "" {
		hasPre = true
		prerelease = strings.Split(pre, ".")
		for _, id := range prerelease {
			if id == "" {
				return nil, fmt.Errorf("empty prerelease identifier")
			}
			if !isValidIdentifier(id) {
				return nil, fmt.Errorf("invalid prerelease identifier: %s", id)
			}
		}
	}

	// Build is ignored for precedence, but we keep it for output

	return &Version{
		raw:         s,
		major:       major,
		minor:       minor,
		patch:       patch,
		prerelease:  prerelease,
		hasPre:      hasPre,
		build:       build,
		originalIdx: idx,
	}, nil
}

func parseNonNegativeInt(s string) (int64, error) {
	if len(s) > 1 && s[0] == '0' {
		return 0, fmt.Errorf("leading zero in version number")
	}
	if len(s) > 30 {
		return 0, fmt.Errorf("version number too long")
	}
	return strconv.ParseInt(s, 10, 64)
}

func isValidIdentifier(id string) bool {
	if id == "" {
		return false
	}
	for i, c := range id {
		if !(c >= '0' && c <= '9' || c >= 'A' && c <= 'Z' || c >= 'a' && c <= 'z' || c == '-') {
			return false
		}
		// Check for leading zero in numeric identifier
		if i == 0 && c >= '0' && c <= '9' {
			// Check if the rest is all digits
			allDigits := true
			for _, ch := range id {
				if !(ch >= '0' && ch <= '9') {
					allDigits = false
					break
				}
			}
			if allDigits && len(id) > 1 && id[0] == '0' {
				return false
			}
		}
	}
	return true
}

func compareVersions(a, b *Version) int {
	// Compare major, minor, patch
	if a.major != b.major {
		return int(a.major - b.major)
	}
	if a.minor != b.minor {
		return int(a.minor - b.minor)
	}
	if a.patch != b.patch {
		return int(a.patch - b.patch)
	}

	// Compare prerelease presence
	if a.hasPre != b.hasPre {
		if a.hasPre {
			return -1
		}
		return 1
	}

	// If both have prerelease, compare them
	if a.hasPre {
		return comparePre(a.prerelease, b.prerelease)
	}

	// Versions are equal (ignoring build)
	return 0
}

func comparePre(a, b []string) int {
	for i := 0; i < len(a) && i < len(b); i++ {
		ai := a[i]
		bi := b[i]

		// Check if both are numeric
		aiNum, aiErr := strconv.ParseInt(ai, 10, 64)
		biNum, biErr := strconv.ParseInt(bi, 10, 64)

		if aiErr == nil && biErr == nil {
			// Both numeric - compare numerically
			if aiNum != biNum {
				return int(aiNum - biNum)
			}
		} else if aiErr == nil {
			// a is numeric, b is not - numeric < non-numeric
			return -1
		} else if biErr == nil {
			// b is numeric, a is not - non-numeric > numeric
			return 1
		} else {
			// Both non-numeric - compare lexicographically
			if ai != bi {
				if ai < bi {
					return -1
				}
				return 1
			}
		}
	}

	// All shared identifiers are equal - the one with fewer identifiers is lower
	if len(a) < len(b) {
		return -1
	}
	if len(a) > len(b) {
		return 1
	}
	return 0
}

func main() {
	var versions []*Version
	var invalidCount int
	var lines []string

	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		lines = append(lines, line)
	}

	// First pass: parse and separate valid/invalid
	for i, line := range lines {
		ver, err := parseVersion(line, i)
		if err != nil {
			invalidCount++
			continue
		}
		versions = append(versions, ver)
	}

	// Sort versions according to semantic version rules
	sort.SliceStable(versions, func(i, j int) bool {
		return compareVersions(versions[i], versions[j]) < 0
	})

	// Output valid versions in sorted order
	for _, ver := range versions {
		fmt.Println(ver.raw)
	}

	// Output invalid count
	fmt.Printf("invalid %d\n", invalidCount)
}
