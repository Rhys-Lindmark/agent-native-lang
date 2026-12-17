package main

import (
	"bufio"
	"fmt"
	"io"
	"math/big"
	"os"
)

func main() {
	var sum big.Int
	var maxPrefix big.Int
	var currentPrefix big.Int

	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if line == "" {
			continue
		}
		var x big.Int
		_, ok := x.SetString(line, 10)
		if !ok {
			fmt.Fprintln(os.Stderr, "ERR")
			os.Exit(0)
		}
		sum.Add(&sum, &x)
		currentPrefix.Add(&currentPrefix, &x)
		if currentPrefix.Cmp(&maxPrefix) > 0 {
			maxPrefix.Set(&currentPrefix)
		}
	}

	if err := scanner.Err(); err != nil && err != io.EOF {
		fmt.Fprintln(os.Stderr, "ERR")
		os.Exit(0)
	}

	fmt.Println(sum.String())
	fmt.Println(maxPrefix.String())
}
