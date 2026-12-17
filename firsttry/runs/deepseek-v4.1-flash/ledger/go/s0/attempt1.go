package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	accounts := make(map[string]int64)
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)

	parseAmount := func(s string) (int64, bool) {
		v, err := strconv.ParseInt(s, 10, 64)
		if err != nil || v <= 0 {
			return 0, false
		}
		return v, true
	}

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		fields := strings.Fields(line)
		if len(fields) == 0 {
			continue
		}
		cmd := fields[0]

		switch cmd {
		case "OPEN":
			if len(fields) != 2 {
				fmt.Println("ERR amount")
				continue
			}
			name := fields[1]
			if _, ok := accounts[name]; ok {
				fmt.Println("ERR exists")
				continue
			}
			accounts[name] = 0
			fmt.Println("OK")

		case "DEPOSIT":
			if len(fields) != 3 {
				fmt.Println("ERR amount")
				continue
			}
			name := fields[1]
			bal, ok := accounts[name]
			if !ok {
				fmt.Println("ERR unknown")
				continue
			}
			amt, ok := parseAmount(fields[2])
			if !ok {
				fmt.Println("ERR amount")
				continue
			}
			accounts[name] = bal + amt
			fmt.Println("OK")

		case "WITHDRAW":
			if len(fields) != 3 {
				fmt.Println("ERR amount")
				continue
			}
			name := fields[1]
			bal, ok := accounts[name]
			if !ok {
				fmt.Println("ERR unknown")
				continue
			}
			amt, ok := parseAmount(fields[2])
			if !ok {
				fmt.Println("ERR amount")
				continue
			}
			if amt > bal {
				fmt.Println("ERR insufficient")
				continue
			}
			accounts[name] = bal - amt
			fmt.Println("OK")

		case "TRANSFER":
			if len(fields) != 4 {
				fmt.Println("ERR amount")
				continue
			}
			from := fields[1]
			to := fields[2]
			fromBal, okFrom := accounts[from]
			_, okTo := accounts[to]
			if !okFrom || !okTo {
				fmt.Println("ERR unknown")
				continue
			}
			if from == to {
				fmt.Println("ERR self")
				continue
			}
			amt, ok := parseAmount(fields[3])
			if !ok {
				fmt.Println("ERR amount")
				continue
			}
			if amt > fromBal {
				fmt.Println("ERR insufficient")
				continue
			}
			accounts[from] = fromBal - amt
			accounts[to] += amt
			fmt.Println("OK")

		case "BALANCE":
			if len(fields) != 2 {
				fmt.Println("ERR amount")
				continue
			}
			name := fields[1]
			bal, ok := accounts[name]
			if !ok {
				fmt.Println("ERR unknown")
				continue
			}
			fmt.Println(bal)

		default:
			fmt.Println("ERR amount")
		}
	}

	var total int64
	for _, v := range accounts {
		total += v
	}
	fmt.Printf("TOTAL %d\n", total)
}
