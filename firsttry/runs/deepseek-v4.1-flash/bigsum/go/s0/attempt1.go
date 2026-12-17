package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 64*1024), 1024*1024)

	sum := new(big.Int)
	prefix := new(big.Int)
	maxPrefix := new(big.Int) // empty prefix => 0

	tmp := new(big.Int)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		tmp, ok := new(big.Int).SetString(line, 10)
		if !ok {
			fmt.Println("ERR")
			return
		}
		sum.Add(sum, tmp)
		prefix.Add(prefix, tmp)
		if prefix.Cmp(maxPrefix) > 0 {
			maxPrefix.Set(prefix)
		}
	}

	fmt.Println(sum.String())
	fmt.Println(maxPrefix.String())
}
