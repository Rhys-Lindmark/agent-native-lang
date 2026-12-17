package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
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
	nStr := strings.TrimSpace(line)
	n, err := strconv.Atoi(nStr)
	if err != nil || n < 0 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	intervals := make([]Interval, 0, n)
	for i := 0; i < n; i++ {
		line, err := reader.ReadString('\n')
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		fields := strings.Fields(strings.TrimSpace(line))
		if len(fields) != 2 {
			fmt.Println("ERR")
			os.Exit(0)
		}
		a, err := strconv.ParseInt(fields[0], 10, 32)
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		b, err := strconv.ParseInt(fields[1], 10, 32)
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		if a > b {
			fmt.Println("ERR")
			os.Exit(0)
		}
		intervals = append(intervals, Interval{Start: int32(a), End: int32(b)})
	}

	if n == 0 {
		return
	}

	sort.Slice(intervals, func(i, j int) bool {
		if intervals[i].Start != intervals[j].Start {
			return intervals[i].Start < intervals[j].Start
		}
		return intervals[i].End < intervals[j].End
	})

	merged := []Interval{intervals[0]}
	for i := 1; i < len(intervals); i++ {
		last := &merged[len(merged)-1]
		curr := intervals[i]
		// Merge if overlapping or adjacent
		// Adjacent means curr.Start <= last.End + 1
		// Overlapping means curr.Start <= last.End
		// Combined: curr.Start <= last.End + 1
		if curr.Start <= last.End+1 {
			if curr.End > last.End {
				last.End = curr.End
			}
		} else {
			merged = append(merged, curr)
		}
	}

	writer := bufio.NewWriter(os.Stdout)
	for _, m := range merged {
		fmt.Fprintf(writer, "%d %d\n", m.Start, m.End)
	}
	writer.Flush()
}
