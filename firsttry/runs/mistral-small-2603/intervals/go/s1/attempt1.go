package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		return // no input
	}

	n, err := strconv.Atoi(strings.TrimSpace(scanner.Text()))
	if err != nil {
		return // invalid n
	}

	if n <= 0 {
		return // nothing to do
	}

	var intervals [][2]int
	for i := 0; i < n && scanner.Scan(); i++ {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		parts := strings.Fields(line)
		if len(parts) != 2 {
			continue // invalid line
		}
		a, err1 := strconv.Atoi(parts[0])
		b, err2 := strconv.Atoi(parts[1])
		if err1 != nil || err2 != nil {
			continue // invalid numbers
		}
		if a > b {
			continue // invalid interval
		}
		intervals = append(intervals, [2]int{a, b})
	}

	if len(intervals) == 0 {
		return
	}

	// Sort intervals by start value
	sort.Slice(intervals, func(i, j int) bool {
		return intervals[i][0] < intervals[j][0]
	})

	merged := [][]int{intervals[0][:]}

	for i := 1; i < len(intervals); i++ {
		current := intervals[i]
		last := merged[len(merged)-1]

		if current[0] <= last[1]+1 {
			// Merge with the last interval
			if current[1] > last[1] {
				last[1] = current[1]
			}
		} else {
			// Add as new interval
			merged = append(merged, current[:])
		}
	}

	for _, interval := range merged {
		fmt.Printf("%d %d\n", interval[0], interval[1])
	}
}
