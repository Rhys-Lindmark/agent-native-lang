package main

import (
	"bufio"
	"fmt"
	"os"
	"regexp"
	"strconv"
	"strings"
)

type Version struct {
	Major, Minor, Patch int
	PreRelease          []string
	Build               string
	Original            string
}

var versionRe = regexp.MustCompile(`^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-.-]+))?$`)

func parseVersion(s string) (*Version, bool) {
	matches := versionRe.FindStringSubmatch(s)
	if matches == nil {
		return nil, false
	}

	major, _ := strconv.Atoi(matches[1])
	minor, _ := strconv.Atoi(matches[2])
	patch, _ := strconv.Atoi(matches[3])
	preRelease := matches[4]
	build := matches[5]
	if build == "" {
		build = "0-"
	}

	ver := &Version{
		Major:      major,
		Minor:      minor,
		Patch:      patch,
		Build:      build,
		Original:   s,
	}

	if preRelease != "" {
		ver.PreRelease = strings.Split(preRelease, ".")
	}

	return ver, true
}

func isNumeric(s string) bool {
	if s == "" {
		return false
	}
	for _, r := range s {
		if r < '0' || r > '9' {
			return false
		}
	}
	return true
}

func comparePreReleases(a, b []string) int {
	for i := 0; i < len(a) && i < len(b); i++ {
		ai, an := a[i]
		bi, bn := b[i]

		if ai == bi {
			continue
		}

		ani := isNumeric(an)
		bni := isNumeric(bn)

		if ani && bni {
			anum, _ := strconv.Atoi(an)
			bnum, _ := strconv.Atoi(bn)
			if anum != bnum {
				return anum - bnum
			}
		} else if ani {
			return -1
		} else if bni {
			return 1
		} else {
			if an < bn {
				return -1
			} else if an > bn {
				return 1
			}
		}
	}

	if len(a) < len(b) {
		return -1
	} else if len(a) > len(b) {
		return 1
	}
	return 0
}

func (v *Version) Less(other *Version) bool {
	if v.Major != other.Major {
		return v.Major < other.Major
	}
	if v.Minor != other.Minor {
		return v.Minor < other.Minor
	}
	if v.Patch != other.Patch {
		return v.Patch < other.Patch
	}

	if len(v.PreRelease) == 0 && len(other.PreRelease) > 0 {
		return false
	}
	if len(v.PreRelease) > 0 && len(other.PreRelease) == 0 {
		return true
	}
	if len(v.PreRelease) > 0 && len(other.PreRelease) > 0 {
		cmp := comparePreReleases(v.PreRelease, other.PreRelease)
		if cmp != 0 {
			return cmp < 0
		}
	}

	return false
}

func main() {
	var versions []*Version
	var invalids int
	var lines []string

	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		lines = append(lines, line)
	}

	for _, line := range lines {
		ver, ok := parseVersion(line)
		if !ok {
			invalids++
			continue
		}

		versions = append(versions, ver)
	}

	for i := 0; i < len(versions); i++ {
		for j := i + 1; j < len(versions); j++ {
			if versions[j].Less(versions[i]) {
				versions[i], versions[j] = versions[j], versions[i]
			}
		}
	}

	for _, ver := range versions {
		fmt.Println(ver.Original)
	}

	fmt.Printf("invalid %d\n", invalids)
}
