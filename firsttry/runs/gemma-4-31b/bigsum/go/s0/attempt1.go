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

	hasInput := false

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
			// we treat it as an error case as per standard competitive programming patterns,
			// though the prompt implies integers are provided.
			fmt.Fprintln(os.Stderr, "ERR")
			os.Exit(0)
		}

		hasInput = true
		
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
		fmt.Fprintln(os.Stderr, "ERR")
		os.Exit(0)
	}

	// If no input was provided, the logic naturally results in 0 and 0
	// because totalSum and maxPrefixSum were initialized to 0.
	fmt.Println(totalSum.String())
	fmt.Println(maxPrefixSum.String())
}
