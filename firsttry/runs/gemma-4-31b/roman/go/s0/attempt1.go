package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

var romanMap = []struct {
	val int
	sym string
}{
	{1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
	{100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
	{10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"},
}

func toRoman(n int) string {
	if n < 1 || n > 3999 {
		return "ERR"
	}
	var res strings.Builder
	for _, entry := range romanMap {
		for n >= entry.val {
			res.WriteString(entry.sym)
			n -= entry.val
		}
	}
	return res.String()
}

func fromRoman(s string) (int, bool) {
	if s == "" {
		return 0, false
	}
	
	// Validate characters and basic structure
	vals := map[rune]int{'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
	var nums []int
	for _, r := range s {
		v, ok := vals[r]
		if !ok {
			return 0, false
		}
		nums = append(nums, v)
	}

	total := 0
	for i := 0; i < len(nums); i++ {
		if i+1 < len(nums) && nums[i+1] > nums[i] {
			total += nums[i+1] - nums[i]
			i++
		} else {
			total += nums[i]
		}
	}

	// Canonical check: Convert back and compare
	if total < 1 || total > 3999 || toRoman(total) != s {
		return 0, false
	}
	return total, true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Fields(line)
		if len(parts) == 0 {
			continue
		}

		cmd := parts[0]
		switch cmd {
		case "toroman":
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			// No sign, no leading zero check
			arg := parts[1]
			if len(arg) > 0 && (arg[0] == '-' || arg[0] == '+' || (arg[0] == '0' && len(arg) > 1)) {
				fmt.Println("ERR")
				continue
			}
			n, err := strconv.Atoi(arg)
			if err != nil || n < 1 || n > 3999 {
				fmt.Println("ERR")
			} else {
				fmt.Println(toRoman(n))
			}

		case "fromroman":
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			val, ok := fromRoman(parts[1])
			if !ok {
				fmt.Println("ERR")
			} else {
				fmt.Println(val)
			}

		case "add":
			if len(parts) != 3 {
				fmt.Println("ERR")
				continue
			}
			v1, ok1 := fromRoman(parts[1])
			v2, ok2 := fromRoman(parts[2])
			if !ok1 || !ok2 {
				fmt.Println("ERR")
			} else {
				sum := v1 + v2
				res := toRoman(sum)
				if res == "ERR" {
					fmt.Println("ERR")
				} else {
					fmt.Println(res)
				}
			}

		default:
			fmt.Println("ERR")
		}
	}
}
