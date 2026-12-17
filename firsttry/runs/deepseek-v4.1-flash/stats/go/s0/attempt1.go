package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	var nums []int64
	lineNo := 0
	valid := true
	errLine := 0

	for {
		line, err := reader.ReadString('\n')
		if len(line) == 0 && err != nil {
			break
		}
		lineNo++
		// strip trailing newline if present
		if n := len(line); n > 0 && line[n-1] == '\n' {
			line = line[:n-1]
		}
		if len(line) == 0 {
			// empty line: skip
		} else if !validInteger(line) {
			if valid {
				valid = false
				errLine = lineNo
			}
		} else {
			if valid {
				v, _ := strconv.ParseInt(line, 10, 64)
				nums = append(nums, v)
			}
		}
		if err == io.EOF {
			break
		}
		if err != nil {
			break
		}
	}

	if !valid {
		fmt.Printf("ERR %d\n", errLine)
		return
	}

	if len(nums) == 0 {
		fmt.Println("EMPTY")
		return
	}

	var sum int64
	for _, v := range nums {
		sum += v
	}

	minV := nums[0]
	maxV := nums[0]
	for _, v := range nums {
		if v < minV {
			minV = v
		}
		if v > maxV {
			maxV = v
		}
	}

	sorted := make([]int64, len(nums))
	copy(sorted, nums)
	sort.Slice(sorted, func(i, j int) bool { return sorted[i] < sorted[j] })
	median := sorted[(len(sorted)-1)/2]

	n := int64(len(nums))
	p := sum
	q := n
	g := gcd(absInt64(p), q)
	p /= g
	q /= g

	fmt.Printf("sum %d\n", sum)
	fmt.Printf("min %d max %d\n", minV, maxV)
	fmt.Printf("median %d\n", median)
	fmt.Printf("mean %d/%d\n", p, q)
}

func validInteger(s string) bool {
	if len(s) == 0 {
		return false
	}
	i := 0
	if s[0] == '-' {
		i = 1
		if len(s) == 1 {
			return false
		}
	}
	for ; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	// check range
	v, err := strconv.ParseInt(s, 10, 64)
	if err != nil {
		return false
	}
	if v < -1000000000 || v > 1000000000 {
		return false
	}
	return true
}

func absInt64(x int64) int64 {
	if x < 0 {
		return -x
	}
	return x
}

func gcd(a, b int64) int64 {
	for b != 0 {
		a, b = b, a%b
	}
	if a == 0 {
		return 1
	}
	return a
}
