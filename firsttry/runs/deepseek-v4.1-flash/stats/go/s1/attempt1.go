package main

import (
	"bufio"
	"fmt"
	"io"
	"math/big"
	"os"
	"sort"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	var nums []int64
	lineNo := 0

	for {
		line, err := reader.ReadString('\n')
		if len(line) == 0 && err == io.EOF {
			break
		}
		lineNo++
		line = strings.TrimSuffix(line, "\n")
		line = strings.TrimSuffix(line, "\r")

		if line == "" {
			if err == io.EOF {
				break
			}
			continue
		}

		valid := true
		var v int64
		s := line
		neg := false
		if s[0] == '-' {
			neg = true
			s = s[1:]
		}
		if len(s) == 0 {
			valid = false
		} else {
			for i := 0; i < len(s); i++ {
				if s[i] < '0' || s[i] > '9' {
					valid = false
					break
				}
			}
		}
		if valid {
			// parse manually to handle leading zeros and overflow
			var val int64 = 0
			overflow := false
			for i := 0; i < len(s); i++ {
				d := int64(s[i] - '0')
				if val > (1000000000-d)/10 && val*10 > 1000000000-d {
					// check more carefully
				}
				val = val*10 + d
				if val > 1000000000 {
					overflow = true
					break
				}
			}
			if overflow || val > 1000000000 {
				valid = false
			} else {
				if neg {
					v = -val
				} else {
					v = val
				}
				if v < -1000000000 || v > 1000000000 {
					valid = false
				}
			}
		}

		if !valid {
			fmt.Printf("ERR %d\n", lineNo)
			return
		}
		nums = append(nums, v)

		if err == io.EOF {
			break
		}
	}

	if len(nums) == 0 {
		fmt.Println("EMPTY")
		return
	}

	var sum int64
	for _, x := range nums {
		sum += x
	}

	sorted := make([]int64, len(nums))
	copy(sorted, nums)
	sort.Slice(sorted, func(i, j int) bool { return sorted[i] < sorted[j] })

	minV := sorted[0]
	maxV := sorted[len(sorted)-1]
	median := sorted[(len(sorted)-1)/2]

	fmt.Printf("sum %d\n", sum)
	fmt.Printf("min %d max %d\n", minV, maxV)
	fmt.Printf("median %d\n", median)

	// exact mean
	num := big.NewInt(sum)
	den := big.NewInt(int64(len(nums)))
	g := new(big.Int).GCD(nil, nil, new(big.Int).Abs(num), den)
	num.Div(num, g)
	den.Div(den, g)
	if den.Sign() < 0 {
		num.Neg(num)
		den.Neg(den)
	}
	fmt.Printf("mean %s/%s\n", num.String(), den.String())
}
