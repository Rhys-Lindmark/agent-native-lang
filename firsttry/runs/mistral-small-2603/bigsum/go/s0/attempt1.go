package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"math/big"
)

func main() {
	var total big.Int
	var prefix big.Int
	var maxPrefix big.Int

	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}

		var x big.Int
		_, err := fmt.Sscanf(line, "%d", &x)
		if err != nil {
			// Ignore non-integer lines as per "one integer per line"
			continue
		}

		// Update total sum
		total.Add(&total, &x)

		// Update prefix sum and max prefix
		prefix.Add(&prefix, &x)
		if prefix.Cmp(&maxPrefix) > 0 {
			maxPrefix.Set(&prefix)
		}
	}

	if err := scanner.Err(); err != nil && err != io.EOF {
		fmt.Fprintln(os.Stderr, "ERR")
		os.Exit(1)
	}

	fmt.Println(total.String())
	fmt.Println(maxPrefix.String())
}
