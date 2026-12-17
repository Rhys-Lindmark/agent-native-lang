package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"sort"
	"strconv"
	"strings"
)

func isValidIntLine(s string) bool {
	if s == "" {
		return true // empty line, skip it
	}
	i := 0
	if s[0] == '-' {
		i = 1
	}
	if i >= len(s) {
		return false // only "-" or no digits after sign
	}
	for j := i; j < len(s); j++ {
		if s[j] < '0' || s[j] > '9' {
			return false
		}
	}
	// Parse to check range
	val, err := strconv.ParseInt(s, 10, 64)
	if err != nil {
		return false
	}
	if val < -1000000000 || val > 1000000000 {
		return false
	}
	return true
}

func parseValidInt(s string) int64 {
	val, _ := strconv.ParseInt(s, 10, 64)
	return val
}

func gcd(a, b int64) int64 {
	a = abs(a)
	b = abs(b)
	for b != 0 {
		a, b = b, a%b
	}
	return a
}

func abs(x int64) int64 {
	if x < 0 {
		return -x
	}
	return x
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var numbers []int64
	lineNum := 0

	for {
		line, err := reader.ReadString('\n')
		if err != nil && len(line) == 0 {
			break
		}
		lineNum++
		// Remove trailing newline if present
		if strings.HasSuffix(line, "\n") {
			line = strings.TrimSuffix(line, "\n")
		}
		if strings.HasSuffix(line, "\r") {
			line = strings.TrimSuffix(line, "\r")
		}

		if !isValidIntLine(line) {
			fmt.Printf("ERR %d\n", lineNum)
			os.Exit(0)
		}

		if line != "" {
			numbers = append(numbers, parseValidInt(line))
		}

		if err != nil {
			break
		}
	}

	if len(numbers) == 0 {
		fmt.Println("EMPTY")
		os.Exit(0)
	}

	sort.Slice(numbers, func(i, j int) bool {
		return numbers[i] < numbers[j]
	})

	count := len(numbers)
	sum := big.NewInt(0)
	for _, v := range numbers {
		sum.Add(sum, big.NewInt(v))
	}

	minVal := numbers[0]
	maxVal := numbers[count-1]
	medianIdx := (count - 1) / 2
	medianVal := numbers[medianIdx]

	// Mean as reduced fraction: sum / count
	num := new(big.Int).Set(sum)
	den := big.NewInt(int64(count))

	g := new(big.Int).GCD(nil, nil, num, den)
	if g.Sign() != 0 {
		num.Div(num, g)
		den.Div(den, g)
	}

	// Ensure denominator is positive
	if den.Sign() < 0 {
		num.Neg(num)
		den.Neg(den)
	}

	fmt.Printf("sum %s\n", sum.String())
	fmt.Printf("min %d max %d\n", minVal, maxVal)
	fmt.Printf("median %d\n", medianVal)
	fmt.Printf("mean %s/%s\n", num.String(), den.String())

	os.Exit(0)
}
