package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
)

// gcd computes the greatest common divisor of a and b.
func gcd(a, b int64) int64 {
	for b != 0 {
		a, b = b, a%b
	}
	if a < 0 {
		return -a
	}
	return a
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	var nums []int64
	lineNum := 0

	for scanner.Scan() {
		lineNum++
		line := scanner.Text()
		if line == "" {
			continue
		}

		// Validation: optional minus, followed by one or more digits
		// No spaces or other characters allowed.
		valid := true
		if len(line) == 0 {
			continue
		}

		start := 0
		if line[0] == '-' {
			start = 1
			if len(line) == 1 {
				valid = false
			}
		}

		for i := start; i < len(line); i++ {
			if line[i] < '0' || line[i] > '9' {
				valid = false
				break
			}
		}

		if !valid {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

		// Parse and range check
		val, err := strconv.ParseInt(line, 10, 64)
		if err != nil || val < -1000000000 || val > 1000000000 {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}
		nums = append(nums, val)
	}

	if len(nums) == 0 {
		fmt.Println("EMPTY")
		return
	}

	// Statistics calculations
	var sum int64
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
	sortedNums := make([]int64, len(nums))
	copy(sortedNums, nums)
	sort.Slice(sortedNums, func(i, j int) bool { return sortedNums[i] < sortedNums[j] })
	median := sortedNums[(len(nums)-1)/2]

	// Mean as reduced fraction
	p := sum
	q := int64(len(nums))
	common := gcd(p, q)
	p /= common
	q /= common

	fmt.Printf("sum %d\n", sum)
	fmt.Printf("min %d max %d\n", minVal, maxVal)
	fmt.Printf("median %d\n", median)
	fmt.Printf("mean %d/%d\n", p, q)
}
