package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

func main() {
	// Use a buffered scanner for efficient reading of stdin
	scanner := bufio.NewScanner(os.Stdin)
	
	// totalSum tracks the running sum of all integers
	totalSum := big.NewInt(0)
	// maxPrefixSum tracks the maximum value totalSum has reached
	maxPrefixSum := big.NewInt(0)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		// Parse the integer from the line
		val := new(big.Int)
		val, ok := val.SetString(line, 10)
		if !ok {
			// If input is not a valid integer, we treat it as an error
			// and exit gracefully as per requirements.
			fmt.Fprintln(os.Stderr, "ERR")
			os.Exit(0)
		}

		// totalSum = totalSum + val
		totalSum.Add(totalSum, val)

		// if totalSum > maxPrefixSum then maxPrefixSum = totalSum
		if totalSum.Cmp(maxPrefixSum) > 0 {
			maxPrefixSum.Set(totalSum)
		}
	}

	if err := scanner.Err(); err != nil {
		fmt.Fprintln(os.Stderr, "ERR")
		os.Exit(0)
	}

	// Print the final total sum and the maximum prefix sum
	fmt.Println(totalSum.String())
	fmt.Println(maxPrefixSum.String())
}
