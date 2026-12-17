package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"regexp"
	"sort"
	"strings"
)

// Version represents a parsed semver for comparison.
type Version struct {
	raw       string
	major     *big.Int
	minor     *big.Int
	patch     *big.Int
	pre       []string
	hasPre    bool
	originalIdx int
}

// Regex to validate the overall structure
var semverRegex = regexp.MustCompile(`^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$`)

func isNumeric(s string) bool {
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

func isValidIdentifier(s string, allowLeadingZero bool) bool {
	if s == "" {
		return false
	}
	// Check for illegal characters
	for _, c := range s {
		if !((c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-') {
			return false
		}
	}
	// Numeric identifiers must not have leading zeros unless they are just '0'
	if isNumeric(s) && !allowLeadingZero && len(s) > 1 && s[0] == '0' {
		return false
	}
	return true
}

func parseVersion(line string, idx int) (*Version, bool) {
	matches := semverRegex.FindStringSubmatch(line)
	if matches == nil {
		return nil, false
	}

	// Validate MAJOR, MINOR, PATCH leading zeros
	for i := 1; i <= 3; i++ {
		s := matches[i]
		if len(s) > 1 && s[0] == '0' {
			return nil, false
		}
	}

	major, _ := new(big.Int).SetString(matches[1], 10)
	minor, _ := new(big.Int).SetString(matches[2], 10)
	patch, _ := new(big.Int).SetString(matches[3], 10)

	var pre []string
	hasPre := false
	if matches[4] != "" {
		hasPre = true
		parts := strings.Split(matches[4], ".")
		for _, p := range parts {
			if !isValidIdentifier(p, false) {
				return nil, false
			}
		}
		pre = parts
	}

	// Validate BUILD metadata
	if matches[5] != "" {
		parts := strings.Split(matches[5], ".")
		for _, p := range parts {
			if !isValidIdentifier(p, true) {
				return nil, false
			}
		}
	}

	return &Version{
		raw:         line,
		major:       major,
		minor:       minor,
		patch:       patch,
		pre:         pre,
		hasPre:      hasPre,
		originalIdx: idx,
	}, true
}

func compareVersions(a, b *Version) int {
	if cmp := a.major.Cmp(b.major); cmp != 0 {
		return cmp
	}
	if cmp := a.minor.Cmp(b.minor); cmp != 0 {
		return cmp
	}
	if cmp := a.patch.Cmp(b.patch); cmp != 0 {
		return cmp
	}

	// Pre-release precedence
	if a.hasPre && !b.hasPre {
		return -1
	}
	if !a.hasPre && b.hasPre {
		return 1
	}
	if !a.hasPre && !b.hasPre {
		return 0
	}

	// Both have pre-releases
	lenA, lenB := len(a.pre), len(b.pre)
	minLen := lenA
	if lenB < minLen {
		minLen = lenB
	}

	for i := 0; i < minLen; i++ {
		sA, sB := a.pre[i], b.pre[i]
		numA, isNumA := sA, isNumeric(sA)
		numB, isNumB := sB, isNumeric(sB)

		if isNumA && isNumB {
			vA, _ := new(big.Int).SetString(numA, 10)
			vB, _ := new(big.Int).SetString(numB, 10)
			if cmp := vA.Cmp(vB); cmp != 0 {
				return cmp
			}
		} else if !isNumA && !isNumB {
			if sA != sB {
				if sA < sB {
					return -1
				}
				return 1
			}
		} else {
			// Numeric identifiers have lower precedence than non-numeric
			if isNumA {
				return -1
			}
			return 1
		}
	}

	if lenA < lenB {
		return -1
	} else if lenA > lenB {
		return 1
	}
	return 0
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	var validVersions []*Version
	invalidCount := 0
	lineIdx := 0

	for scanner.Scan() {
		line := scanner.Text()
		lineIdx++
		if line == "" {
			continue
		}
		v, ok := parseVersion(line, lineIdx)
		if ok {
			validVersions = append(validVersions, v)
		} else {
			invalidCount++
		}
	}

	sort.SliceStable(validVersions, func(i, j int) bool {
		return compareVersions(validVersions[i], validVersions[j]) < 0
	})

	for _, v := range validVersions {
		fmt.Println(v.raw)
	}
	fmt.Printf("invalid %d\n", invalidCount)
}
