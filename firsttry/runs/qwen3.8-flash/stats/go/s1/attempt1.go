package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"sort"
	"strconv"
)

func isValidIntegerLine(s string) bool {
	if len(s) == 0 {
		return false // empty lines are skipped, not validated as integers
	}
	
	i := 0
	if s[0] == '-' {
		i = 1
	}
	
	if i >= len(s) {
		return false // just "-" or nothing after minus
	}
	
	for j := i; j < len(s); j++ {
		if s[j] < '0' || s[j] > '9' {
			return false
		}
	}
	
	return true
}

func parseAndValidate(s string) (int64, bool) {
	// Check format first
	if !isValidIntegerLine(s) {
		return 0, false
	}
	
	// Parse the integer
	val, err := strconv.ParseInt(s, 10, 64)
	if err != nil {
		return 0, false
	}
	
	// Check range: -1000000000 <= v <= 1000000000
	if val < -1000000000 || val > 1000000000 {
		return 0, false
	}
	
	return val, true
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var numbers []int64
	lineNum := 0
	
	for {
		line, err := reader.ReadString('\n')
		if err != nil && line == "" {
			break
		}
		
		// Remove trailing newline if present
		if len(line) > 0 && line[len(line)-1] == '\n' {
			line = line[:len(line)-1]
		}
		
		lineNum++
		
		// Empty line: skip it
		if line == "" {
			continue
		}
		
		val, ok := parseAndValidate(line)
		if !ok {
			fmt.Printf("ERR %d\n", lineNum)
			os.Exit(0)
		}
		
		numbers = append(numbers, val)
		
		if err != nil {
			break
		}
	}
	
	count := len(numbers)
	if count == 0 {
		fmt.Println("EMPTY")
		os.Exit(0)
	}
	
	// Calculate sum
	var sum int64 = 0
	for _, n := range numbers {
		sum += n
	}
	
	// Find min and max
	minVal := numbers[0]
	maxVal := numbers[0]
	for _, n := range numbers {
		if n < minVal {
			minVal = n
		}
		if n > maxVal {
			maxVal = n
		}
	}
	
	// Sort for median
	sorted := make([]int64, count)
	copy(sorted, numbers)
	sort.Slice(sorted, func(i, j int) bool {
		return sorted[i] < sorted[j]
	})
	
	// Lower median at index (count - 1) / 2
	medianIdx := (count - 1) / 2
	median := sorted[medianIdx]
	
	// Mean as reduced fraction: sum/count
	// Use big.Int to handle potential overflow in GCD calculation properly
	sumBig := new(big.Int).SetInt64(sum)
	countBig := new(big.Int).SetInt64(int64(count))
	
	gcd := new(big.Int).GCD(nil, nil, sumBig, countBig)
	
	numerator := new(big.Int).Div(sumBig, gcd)
	denominator := new(big.Int).Div(countBig, gcd)
	
	// Ensure denominator is positive
	if denominator.Sign() < 0 {
		numerator.Neg(numerator)
		denominator.Neg(denominator)
	}
	
	fmt.Printf("sum %d\n", sum)
	fmt.Printf("min %d max %d\n", minVal, maxVal)
	fmt.Printf("median %d\n", median)
	fmt.Printf("mean %s/%s\n", numerator.String(), denominator.String())
}
