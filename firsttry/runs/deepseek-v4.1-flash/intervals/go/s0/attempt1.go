package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
)

type Interval struct {
	a, b int64
}

func main() {
	reader := bufio.NewReaderSize(os.Stdin, 1<<20)
	writer := bufio.NewWriterSize(os.Stdout, 1<<20)
	defer writer.Flush()

	var n int
	if _, err := fmt.Fscan(reader, &n); err != nil {
		fmt.Fprintln(writer, "ERR")
		return
	}

	if n < 0 || n > 100000 {
		fmt.Fprintln(writer, "ERR")
		return
	}

	if n == 0 {
		return
	}

	intervals := make([]Interval, 0, n)
	for i := 0; i < n; i++ {
		var a, b int64
		if _, err := fmt.Fscan(reader, &a, &b); err != nil {
			fmt.Fprintln(writer, "ERR")
			return
		}
		if a > b {
			fmt.Fprintln(writer, "ERR")
			return
		}
		intervals = append(intervals, Interval{a, b})
	}

	sort.Slice(intervals, func(i, j int) bool {
		if intervals[i].a != intervals[j].a {
			return intervals[i].a < intervals[j].a
		}
		return intervals[i].b < intervals[j].b
	})

	merged := make([]Interval, 0, n)
	cur := intervals[0]
	for i := 1; i < n; i++ {
		next := intervals[i]
		// Merge if overlapping or adjacent (next.a <= cur.b + 1)
		if next.a <= cur.b+1 {
			if next.b > cur.b {
				cur.b = next.b
			}
		} else {
			merged = append(merged, cur)
			cur = next
		}
	}
	merged = append(merged, cur)

	for _, iv := range merged {
		fmt.Fprintf(writer, "%d %d\n", iv.a, iv.b)
	}
}
