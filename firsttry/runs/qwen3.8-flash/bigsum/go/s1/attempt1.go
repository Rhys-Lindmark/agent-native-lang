package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strconv"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	totalSum := new(big.Int)
	maxPrefixSum := big.NewInt(0) // empty prefix sum is 0, and it's never less than 0
	currentPrefixSum := new(big.Int)

	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			break
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}

		x, err := strconv.ParseInt(line, 10, 64)
		if err != nil {
			// If parsing fails, we might have numbers that don't fit in int64?
			// The problem says |x| <= 10^18, which fits in int64.
			// But let's be safe and use big.Int for parsing if needed.
			bx, ok := new(big.Int).SetString(line, 10)
			if !ok {
				// Invalid input, but the problem guarantees valid integers.
				// We'll just skip or handle error. Let's print ERR and exit with status 0.
				fmt.Println("ERR")
				os.Exit(0)
			}
			// Use bx as a big.Int
			currentPrefixSum.Add(currentPrefixSum, bx)
			totalSum.Add(totalSum, bx)
			if currentPrefixSum.Cmp(maxPrefixSum) > 0 {
				maxPrefixSum.Set(currentPrefixSum)
			}
			continue
		}

		// Convert x to big.Int
		bx := big.NewInt(x)
		currentPrefixSum.Add(currentPrefixSum, bx)
		totalSum.Add(totalSum, bx)
		if currentPrefixSum.Cmp(maxPrefixSum) > 0 {
			maxPrefixSum.Set(currentPrefixSum)
		}
	}

	fmt.Println(totalSum.String())
	fmt.Println(maxPrefixSum.String())
	os.Exit(0)
}
