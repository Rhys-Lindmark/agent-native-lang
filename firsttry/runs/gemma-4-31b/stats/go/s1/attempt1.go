package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
)

// gcd computes the greatest common divisor of two integers
func gcd(a, b int64) int64 {
	if a < 0 {
		a = -a
	}
	if b < 0 {
		b = -b
	}
	for b != 0 {
		a %= b
		a, b = b, a
	}
	return a
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	var nums []int64
	lineCount := 0

	for scanner.Scan() {
		lineCount++
		line := scanner.Text()
		if line == "" {
			continue
		}

		// Validation: Must be optional '-' followed by one or more digits
		// No spaces allowed.
		isValid := true
		if len(line) == 0 {
			continue
		}
		
		start := 0
		if line[0] == '-' {
			if len(line) == 1 {
				isValid = false
			} else {
				start = 1
			}
		}
		
		for i := start; i < len(line); i++ {
			if line[i] < '0' || line[i] > '9' {
				isValid = false
				break
			}
		}

		if !isValid {
			fmt.Printf("ERR %d\n", lineCount)
			return
		}

		// Range check: -1,000,000,000 <= v <= 1,000,000,000
		val, err := strconv.ParseInt(line, 10, 64)
		if err != nil || val < -1000000000 || val > 1000000000 {
			fmt.Printf("ERR %d\n", lineCount)
			return
		}
		nums = append(nums, val)
	}

	// Handle scanner errors (though unlikely given constraints)
	if err := scanner.Err(); err != nil {
		// In a real contest/env, we'd handle this, but standard input usually just ends.
	}

	if len(nums) == 0 {
		fmt.Println("EMPTY")
		return
	}

	// Calculate Statistics
	var sum int64 = 0
	minVal := nums[0]
	maxVal := nums[0]

	for _, v := range nums {
		sum += v
		if v < minVal {
			minVal = v
		}
		if v > maxVal {
			maxVal = v
		}
	}

	// Median
	sort.Slice(nums, func(i, j int) bool { return nums[i] < nums[j] })
	medianIdx := (len(nums) - 1) / 2
	median := nums[medianIdx]

	// Mean as reduced fraction
	p := sum
	q := int64(len(nums))
	common := gcd(p, q)
	p /= common
	q /= common

	// Output
	fmt.Printf("sum %d\n", sum)
	fmt.Printf("min %d max %d\n", minVal, maxVal)
	fmt.Printf("median %d\n", median)
	fmt.Printf("mean %d/%d\n", p, q)
}
