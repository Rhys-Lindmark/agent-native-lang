package main

import (
	"bufio"
	"math/big"
	"os"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	var lines []string

	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			break
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		lines = append(lines, line)
	}

	totalSum := new(big.Int).SetInt64(0)
	currentPrefix := new(big.Int).SetInt64(0)
	maxPrefix := new(big.Int).SetInt64(0)

	for _, s := range lines {
		x, ok := new(big.Int).SetString(s, 10)
		if !ok {
			os.Stdout.WriteString("ERR\n")
			os.Exit(0)
		}
		totalSum.Add(totalSum, x)
		currentPrefix.Add(currentPrefix, x)
		if currentPrefix.Cmp(maxPrefix) > 0 {
			maxPrefix.Set(currentPrefix)
		}
	}

	os.Stdout.WriteString(totalSum.String() + "\n")
	os.Stdout.WriteString(maxPrefix.String() + "\n")
	os.Exit(0)
}
