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

// Version stores the original string and the parsed components for comparison.
type Version struct {
	original string
	major    *big.Int
	minor    *big.Int
	patch    *big.Int
	pre      []string
	index    int // for stable sorting
}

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

// validateNumeric checks if a string is a valid decimal integer with no leading zeros
func validateNumeric(s string) bool {
	if s == "" {
		return false
	}
	if len(s) > 1 && s[0] == '0' {
		return false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return false
		}
	}
	return true
}

func parseVersion(line string, idx int) (*Version, bool) {
	// Regex to split into basic components: MAJOR.MINOR.PATCH, PRERELEASE, BUILD
	// SemVer 2.0.0 grammar simplified for the task
	re := regexp.MustCompile(`^([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$`)
	matches := re.FindStringSubmatch(line)
	if matches == nil {
		return nil, false
	}

	// Validate MAJOR, MINOR, PATCH leading zeros
	if !validateNumeric(matches[1]) || !validateNumeric(matches[2]) || !validateNumeric(matches[3]) {
		return nil, false
	}

	maj := new(big.Int)
	maj.SetString(matches[1], 10)
	min := new(big.Int)
	min.SetString(matches[2], 10)
	pat := new(big.Int)
	pat.SetString(matches[3], 10)

	preStr := matches[4]
	var preIds []string
	if preStr != "" {
		preIds = strings.Split(preStr, ".")
		for _, id := range preIds {
			if id == "" {
				return nil, false
			}
			if isNumeric(id) && !validateNumeric(id) {
				return nil, false
			}
		}
	}

	buildStr := matches[5]
	if buildStr != "" {
		buildIds := strings.Split(buildStr, ".")
		for _, id := range buildIds {
			if id == "" {
				return nil, false
			}
		}
	}

	return &Version{
		original: line,
		major:    maj,
		minor:    min,
		patch:    pat,
		pre:      preIds,
		index:    idx,
	}, true
}

func compareVersions(a, b *Version) int {
	if a.major.Cmp(b.major) != 0 {
		return a.major.Cmp(b.major)
	}
	if a.minor.Cmp(b.minor) != 0 {
		return a.minor.Cmp(b.minor)
	}
	if a.patch.Cmp(b.patch) != 0 {
		return a.patch.Cmp(b.patch)
	}

	// Pre-release precedence
	hasPreA := len(a.pre) > 0
	hasPreB := len(b.pre) > 0

	if hasPreA && !hasPreB {
		return -1 // Version with pre-release is lower
	}
	if !hasPreA && hasPreB {
		return 1
	}
	if !hasPreA && !hasPreB {
		return 0
	}

	// Both have pre-release, compare identifier by identifier
	lenA := len(a.pre)
	lenB := len(b.pre)
	minLen := lenA
	if lenB < minLen {
		minLen = lenB
	}

	for i := 0; i < minLen; i++ {
		idA := a.pre[i]
		idB := b.pre[i]
		numA := isNumeric(idA)
		numB := isNumeric(idB)

		if numA && numB {
			// Numeric comparison
			vA := new(big.Int)
			vA.SetString(idA, 10)
			vB := new(big.Int)
			vB.SetString(idB, 10)
			cmp := vA.Cmp(vB)
			if cmp != 0 {
				return cmp
			}
		} else if !numA && !numB {
			// ASCII comparison
			if idA < idB {
				return -1
			}
			if idA > idB {
				return 1
			}
		} else {
			// Numeric identifier is lower than non-numeric
			if numA {
				return -1
			}
			return 1
		}
	}

	if lenA < lenB {
		return -1
	}
	if lenA > lenB {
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
		if line == "" {
			continue
		}
		v, ok := parseVersion(line, lineIdx)
		if ok {
			validVersions = append(validVersions, v)
		} else {
			invalidCount++
		}
		lineIdx++
	}

	sort.SliceStable(validVersions, func(i, j int) bool {
		return compareVersions(validVersions[i], validVersions[j]) < 0
	})

	for _, v := range validVersions {
		fmt.Println(v.original)
	}
	fmt.Printf("invalid %d\n", invalidCount)
}
