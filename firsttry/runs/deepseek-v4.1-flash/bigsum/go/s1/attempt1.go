package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

func main() {
	reader := bufio.NewReaderSize(os.Stdin, 1<<20)
	writer := bufio.NewWriterSize(os.Stdout, 1<<20)
	defer writer.Flush()

	sum := new(big.Int)
	prefix := new(big.Int)
	maxPrefix := new(big.Int)
	tmp := new(big.Int)

	for {
		line, err := reader.ReadString('\n')
		if len(line) > 0 {
			s := strings.TrimSpace(line)
			if s != "" {
				if _, ok := tmp.SetString(s, 10); !ok {
					fmt.Fprintln(writer, "ERR")
					return
				}
				sum.Add(sum, tmp)
				prefix.Add(prefix, tmp)
				if prefix.Cmp(maxPrefix) > 0 {
					maxPrefix.Set(prefix)
				}
			}
		}
		if err != nil {
			break
		}
	}

	fmt.Fprintln(writer, sum.String())
	fmt.Fprintln(writer, maxPrefix.String())
}
