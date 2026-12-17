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

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		fields := strings.Fields(line)
		cmd := fields[0]

		switch cmd {
		case "OPEN":
			if len(fields) < 2 {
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
			if len(fields) < 3 {
				fmt.Println("ERR amount")
				continue
			}
			name := fields[1]
			amt, err := parsePositive(fields[2])
			if _, ok := accounts[name]; !ok {
				fmt.Println("ERR unknown")
				continue
			}
			if err != nil {
				fmt.Println("ERR amount")
				continue
			}
			accounts[name] += amt
			fmt.Println("OK")

		case "WITHDRAW":
			if len(fields) < 3 {
				fmt.Println("ERR amount")
				continue
			}
			name := fields[1]
			amt, err := parsePositive(fields[2])
			if _, ok := accounts[name]; !ok {
				fmt.Println("ERR unknown")
				continue
			}
			if err != nil {
				fmt.Println("ERR amount")
				continue
			}
			if accounts[name] < amt {
				fmt.Println("ERR insufficient")
				continue
			}
			accounts[name] -= amt
			fmt.Println("OK")

		case "TRANSFER":
			if len(fields) < 4 {
				fmt.Println("ERR amount")
				continue
			}
			from, to := fields[1], fields[2]
			amt, err := parsePositive(fields[3])
			_, fromOk := accounts[from]
			_, toOk := accounts[to]
			if !fromOk || !toOk {
				fmt.Println("ERR unknown")
				continue
			}
			if from == to {
				fmt.Println("ERR self")
				continue
			}
			if err != nil {
				fmt.Println("ERR amount")
				continue
			}
			if accounts[from] < amt {
				fmt.Println("ERR insufficient")
				continue
			}
			accounts[from] -= amt
			accounts[to] += amt
			fmt.Println("OK")

		case "BALANCE":
			if len(fields) < 2 {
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

func parsePositive(s string) (int64, error) {
	n, err := strconv.ParseInt(s, 10, 64)
	if err != nil {
		return 0, err
	}
	if n <= 0 {
		return 0, fmt.Errorf("not positive")
	}
	return n, nil
}
