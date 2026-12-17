package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
)

// Interval represents a closed integer interval [start, end]
type Interval struct {
	start, end int
}

func main() {
	// Use a buffered reader for performance with up to 100,000 lines
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	var n int
	_, err := fmt.Fscanf(reader, "%d\n", &n)
	if err != nil {
		// If n cannot be read or is 0, we exit silently as per requirements
		return
	}

	if n <= 0 {
		return
	}

	intervals := make([]Interval, 0, n)
	for i := 0; i < n; i++ {
		var a, b int
		_, err := fmt.Fscanf(reader, "%d %d\n", &a, &b)
		if err != nil {
			// Depending on input quality, we might break or handle error.
			// Given the constraints, we assume valid input.
			break
		}
		intervals = append(intervals, Interval{start: a, end: b})
	}

	if len(intervals) == 0 {
		return
	}

	// Sort intervals by start point to allow linear merging
	sort.Slice(intervals, func(i, j int) bool {
		if intervals[i].start == intervals[j].start {
			return intervals[i].end < intervals[j].end
		}
		return intervals[i].start < intervals[j].start
	})

	// Merge logic
	merged := make([]Interval, 0, len(intervals))
	current := intervals[0]

	for i := 1; i < len(intervals); i++ {
		next := intervals[i]
		// Intervals overlap or are adjacent if next.start <= current.end + 1
		// Example: [1, 2] and [3, 4] -> 3 <= 2 + 1 is true, merge to [1, 4]
		if next.start <= current.end+1 {
			if next.end > current.end {
				current.end = next.end
			}
		} else {
			merged = append(merged, current)
			current = next
		}
	}
	merged = append(merged, current)

	// Print the resulting merged intervals
	for _, interval := range merged {
		fmt.Fprintf(writer, "%d %d\n", interval.start, interval.end)
	}
}
