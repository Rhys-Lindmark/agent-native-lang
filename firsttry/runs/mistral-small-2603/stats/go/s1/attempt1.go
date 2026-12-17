package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"strings"
)

func main() {
	lines := readLines(os.Stdin)
	nums, firstInvalid := parseNumbers(lines)
	if firstInvalid != 0 {
		fmt.Printf("ERR %d\n", firstInvalid)
		return
	}

	if len(nums) == 0 {
		fmt.Println("EMPTY")
		return
	}

	sum := 0
	for _, v := range nums {
		sum += v
	}
	min, max := nums[0], nums[0]
	for _, v := range nums[1:] {
		if v < min {
			min = v
		}
		if v > max {
			max = v
		}
	}

	sort.Ints(nums)
	median := nums[(len(nums)-1)/2]

	meanNum, meanDen := reduceFraction(sum, len(nums))
	meanStr := fmt.Sprintf("%d/%d", meanNum, meanDen)

	fmt.Printf("sum %d\n", sum)
	fmt.Printf("min %d max %d\n", min, max)
	fmt.Printf("median %d\n", median)
	fmt.Printf("mean %s\n", meanStr)
}

func readLines(r io.Reader) []string {
	var lines []string
	scanner := bufio.NewScanner(r)
	for scanner.Scan() {
		lines = append(lines, scanner.Text())
	}
	return lines
}

func parseNumbers(lines []string) ([]int, int) {
	var nums []int
	for i, line := range lines {
		if strings.TrimSpace(line) == "" {
			continue
		}

		// Check for valid format
		if len(line) == 0 {
			continue
		}

		s := line
		if s[0] == '-' {
			if len(s) == 1 {
				return nil, i + 1
			}
			s = s[1:]
		}

		if s == "" || len(s) > 10 {
			return nil, i + 1
		}

		for _, c := range s {
			if c < '0' || c > '9' {
				return nil, i + 1
			}
		}

		// Check for leading zeros (except single zero)
		if len(s) > 1 && s[0] == '0' {
			return nil, i + 1
		}

		val, err := strconv.Atoi(line)
		if err != nil || val < -1000000000 || val > 1000000000 {
			return nil, i + 1
		}

		nums = append(nums, val)
	}
	return nums, 0
}

func reduceFraction(n, d int) (int, int) {
	if d == 0 {
		return 0, 1
	}
	g := gcd(abs(n), abs(d))
	return n / g, d / g
}

func gcd(a, b int) int {
	for b != 0 {
		a, b = b, a%b
	}
	return a
}

func abs(x int) int {
	if x < 0 {
		return -x
	}
	return x
}
