package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
)

func main() {
	nums := []int{}
	scanner := bufio.NewScanner(os.Stdin)

	lineNum := 0
	for scanner.Scan() {
		lineNum++
		line := scanner.Text()

		if strings.TrimSpace(line) == "" {
			continue // skip empty lines
		}

		if len(line) > 11 || len(line) > 0 && line[0] == '-' && len(line) > 10 {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

		num, err := strconv.Atoi(line)
		if err != nil {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

		if num < -1000000000 || num > 1000000000 {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}

		nums = append(nums, num)
	}

	if err := scanner.Err(); err != nil {
		if err == io.EOF {
			// Handle case where last line lacks newline
			if len(scanner.Bytes()) > 0 {
				lineNum++
				line := string(scanner.Bytes())
				if strings.TrimSpace(line) == "" {
					// Still skip empty
				} else if len(line) > 11 || len(line) > 0 && line[0] == '-' && len(line) > 10 {
					fmt.Printf("ERR %d\n", lineNum)
					return
				} else {
					num, err := strconv.Atoi(line)
					if err != nil {
						fmt.Printf("ERR %d\n", lineNum)
						return
					}
					if num < -1000000000 || num > 1000000000 {
						fmt.Printf("ERR %d\n", lineNum)
						return
					}
					nums = append(nums, num)
				}
			}
		} else {
			fmt.Printf("ERR %d\n", lineNum)
			return
		}
	}

	if len(nums) == 0 {
		fmt.Println("EMPTY")
		return
	}

	// Calculate sum
	sum := 0
	for _, num := range nums {
		sum += num
	}

	// Find min and max
	min := nums[0]
	max := nums[0]
	for _, num := range nums {
		if num < min {
			min = num
		}
		if num > max {
			max = num
		}
	}

	// Calculate median
	// Make a copy to sort
	sorted := make([]int, len(nums))
	copy(sorted, nums)
	for i := 0; i < len(sorted); i++ {
		for j := i + 1; j < len(sorted); j++ {
			if sorted[i] > sorted[j] {
				sorted[i], sorted[j] = sorted[j], sorted[i]
			}
		}
	}
	median := sorted[(len(sorted)-1)/2]

	// Calculate mean as reduced fraction
	meanNum, meanDen := sum, len(nums)
	if meanDen < 0 {
		meanNum = -meanNum
		meanDen = -meanDen
	}

	// Reduce fraction
	g := gcd(abs(meanNum), meanDen)
	meanNum /= g
	meanDen /= g

	fmt.Printf("sum %d\n", sum)
	fmt.Printf("min %d max %d\n", min, max)
	fmt.Printf("median %d\n", median)
	fmt.Printf("mean %d/%d\n", meanNum, meanDen)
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
