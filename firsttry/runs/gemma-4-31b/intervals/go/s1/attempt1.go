package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
)

// Interval represents a closed integer interval [Start, End]
type Interval struct {
	Start, End int
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	var n int
	_, err := fmt.Fscanf(reader, "%d\n", &n)
	if err != nil {
		// If input is empty or malformed, we exit gracefully as per requirements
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
			break
		}
		intervals = append(intervals, Interval{Start: a, End: b})
	}

	// Sort intervals by start point
	sort.Slice(intervals, func(i, j int) bool {
		if intervals[i].Start == intervals[j].Start {
			return intervals[i].End < intervals[j].End
		}
		return intervals[i].Start < intervals[j].Start
	})

	if len(intervals) == 0 {
		return
	}

	// Merge intervals
	merged := make([]Interval, 0)
	current := intervals[0]

	for i := 1; i < len(intervals); i++ {
		next := intervals[i]
		// Two intervals [a, b] and [c, d] merge if they overlap 
		// OR if they are adjacent (b + 1 >= c).
		if next.Start <= current.End+1 {
			if next.End > current.End {
				current.End = next.End
			}
		} else {
			merged = append(merged, current)
			current = next
		}
	}
	merged = append(merged, current)

	// Print the result
	for _, interval := range merged {
		fmt.Fprintf(writer, "%d %d\n", interval.Start, interval.End)
	}
}
