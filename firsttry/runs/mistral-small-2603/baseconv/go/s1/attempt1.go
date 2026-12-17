package main

import (
	"bufio"
	"fmt"
	"io"
	"math/big"
	"os"
	"strconv"
	"strings"
)

func main() {
	in := bufio.NewReader(os.Stdin)
	for {
		line, err := in.ReadString('\n')
		if err != nil {
			if err == io.EOF {
				break
			}
			continue
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		parts := strings.Split(line, " ")
		if len(parts) != 3 {
			fmt.Println("ERR")
			continue
		}
		fStr, tStr, dStr := parts[0], parts[1], parts[2]

		fBase, err := strconv.ParseInt(fStr, 10, 64)
		if err != nil || fBase < 2 || fBase > 36 {
			fmt.Println("ERR")
			continue
		}

		tBase, err := strconv.ParseInt(tStr, 10, 64)
		if err != nil || tBase < 2 || tBase > 36 {
			fmt.Println("ERR")
			continue
		}

		validDigits := "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
		dNorm := strings.ToUpper(dStr)
		for _, ch := range dNorm {
			if !strings.ContainsRune(validDigits[:fBase], ch) {
				fmt.Println("ERR")
				goto next
			}
		}

		n := new(big.Int)
		_, ok := n.SetString(dStr, int(fBase))
		if !ok {
			fmt.Println("ERR")
			goto next
		}

		if n.Cmp(new(big.Int).Lsh(big.NewInt(1), 64)) >= 0 {
			fmt.Println("OVERFLOW")
			goto next
		}

		if n.Sign() == 0 {
			fmt.Println("0")
			goto next
		}

		fmt.Println(n.Append([]byte{}, int(tBase)))
	next:
	}
}
