package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
)

func main() {
	// Use a buffered scanner for efficient reading of stdin
	scanner := bufio.NewScanner(os.Stdin)

	totalSum := big.NewInt(0)
	maxPrefixSum := big.NewInt(0)
	currentPrefixSum := big.NewInt(0)

	for scanner.Scan() {
		line := scanner.Text()
		// Skip blank lines
		if line == "" {
			continue
		}

		// Parse the integer using big.Int to handle values up to 10^18 and sums exceeding 64 bits
		val := new(big.Int)
		_, ok := val.SetString(line, 10)
		if !ok {
			// If the line contains something that isn't a valid integer,
			// print ERR and exit with status 0 as requested.
			fmt.Println("ERR")
			os.Exit(0)
		}

		// Update total sum
		totalSum.Add(totalSum, val)

		// Update current prefix sum
		currentPrefixSum.Add(currentPrefixSum, val)

		// Update max prefix sum if current is larger
		if currentPrefixSum.Cmp(maxPrefixSum) > 0 {
			maxPrefixSum.Set(currentPrefixSum)
		}
	}

	if err := scanner.Err(); err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	// Print the total sum and the maximum prefix sum
	fmt.Println(totalSum.String())
	fmt.Println(maxPrefixSum.String())
}
