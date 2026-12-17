package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
)

type Interval struct {
	Start int32
	End   int32
}

func main() {
	reader := bufio.NewReader(os.Stdin)

	line, err := reader.ReadString('\n')
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}
	nStr := line[:len(line)-1] // remove newline
	n, err := strconv.Atoi(nStr)
	if err != nil || n < 0 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	if n == 0 {
		os.Exit(0)
	}

	intervals := make([]Interval, 0, n)
	for i := 0; i < n; i++ {
		line, err := reader.ReadString('\n')
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		line = line[:len(line)-1] // remove newline
		var a, b int32
		_, err = fmt.Sscanf(line, "%d %d", &a, &b)
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		if a > b {
			a, b = b, a
		}
		intervals = append(intervals, Interval{Start: a, End: b})
	}

	sort.Slice(intervals, func(i, j int) bool {
		if intervals[i].Start != intervals[j].Start {
			return intervals[i].Start < intervals[j].Start
		}
		return intervals[i].End < intervals[j].End
	})

	merged := []Interval{}
	current := intervals[0]
	for i := 1; i < len(intervals); i++ {
		next := intervals[i]
		// Merge if overlapping or adjacent (next.Start <= current.End + 1)
		// Since we're dealing with integers, [1,2] and [3,4] merge because 3 <= 2+1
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

	writer := bufio.NewWriter(os.Stdout)
	for _, iv := range merged {
		fmt.Fprintf(writer, "%d %d\n", iv.Start, iv.End)
	}
	writer.Flush()
	os.Exit(0)
}
