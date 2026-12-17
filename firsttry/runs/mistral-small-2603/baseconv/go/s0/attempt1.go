package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strconv"
	"strings"
	"unicode"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		tokens := strings.Fields(line)
		if len(tokens) != 3 {
			fmt.Println("ERR")
			continue
		}

		fromBaseStr := tokens[0]
		toBaseStr := tokens[1]
		digits := tokens[2]

		fromBase, err := strconv.ParseInt(fromBaseStr, 10, 64)
		if err != nil || fromBase < 2 || fromBase > 36 {
			fmt.Println("ERR")
			continue
		}

		toBase, err := strconv.ParseInt(toBaseStr, 10, 64)
		if err != nil || toBase < 2 || toBase > 36 {
			fmt.Println("ERR")
			continue
		}

		// Validate digits and convert to number
		var num big.Int
		for _, r := range digits {
			if !unicode.IsDigit(r) && !unicode.IsLetter(r) {
				num.SetInt64(-1) // Invalid digit
				break
			}
			var val int
			if unicode.IsDigit(r) {
				val = int(r - '0')
			} else {
				if unicode.IsUpper(r) {
					val = int(r - 'A' + 10)
				} else {
					val = int(r - 'a' + 10)
				}
			}
			if val >= int(fromBase) {
				num.SetInt64(-1) // Invalid digit for base
				break
			}
			num.Mul(&num, big.NewInt(int64(fromBase)))
			num.Add(&num, big.NewInt(int64(val)))
		}

		if num.Cmp(big.NewInt(-1)) == 0 {
			fmt.Println("ERR")
			continue
		}

		if num.Cmp(new(big.Int).Lsh(big.NewInt(1), 64)) >= 0 {
			fmt.Println("OVERFLOW")
			continue
		}

		// Convert to target base
		if num.Cmp(big.NewInt(0)) == 0 {
			fmt.Println("0")
			continue
		}

		digitsOut := make([]rune, 0, 64)
		n := new(big.Int).Set(&num)
		for n.Cmp(big.NewInt(0)) > 0 {
			rem := new(big.Int)
			n.DivMod(n, big.NewInt(int64(toBase)), rem)
			d := rem.Int64()
			var r rune
			if d < 10 {
				r = rune('0' + d)
			} else {
				r = rune('a' + d - 10)
			}
			digitsOut = append(digitsOut, r)
		}

		// Reverse the digits
		for i, j := 0, len(digitsOut)-1; i < j; i, j = i+1, j-1 {
			digitsOut[i], digitsOut[j] = digitsOut[j], digitsOut[i]
		}

		fmt.Println(string(digitsOut))
	}
}
