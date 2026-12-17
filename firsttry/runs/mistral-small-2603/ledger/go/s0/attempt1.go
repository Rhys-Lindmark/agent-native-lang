package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Account struct {
	name     string
	balance  int
}

func main() {
	accounts := make(map[string]*Account)
	scanner := bufio.NewScanner(os.Stdin)

	var outputLines []string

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
		var result string

		switch cmd {
		case "OPEN":
			if len(parts) != 2 {
				result = "ERR exists"
				break
			}
			name := parts[1]
			if _, exists := accounts[name]; exists {
				result = "ERR exists"
			} else {
				accounts[name] = &Account{name: name, balance: 0}
				result = "OK"
			}

		case "DEPOSIT":
			if len(parts) != 3 {
				result = "ERR amount"
				break
			}
			name := parts[1]
			amt, err := strconv.Atoi(parts[2])
			if err != nil || amt <= 0 {
				result = "ERR amount"
				break
			}
			acc, exists := accounts[name]
			if !exists {
				result = "ERR unknown"
				break
			}
			acc.balance += amt
			result = "OK"

		case "WITHDRAW":
			if len(parts) != 3 {
				result = "ERR amount"
				break
			}
			name := parts[1]
			amt, err := strconv.Atoi(parts[2])
			if err != nil || amt <= 0 {
				result = "ERR amount"
				break
			}
			acc, exists := accounts[name]
			if !exists {
				result = "ERR unknown"
				break
			}
			if acc.balance < amt {
				result = "ERR insufficient"
				break
			}
			acc.balance -= amt
			result = "OK"

		case "TRANSFER":
			if len(parts) != 4 {
				result = "ERR amount"
				break
			}
			from := parts[1]
			to := parts[2]
			amt, err := strconv.Atoi(parts[3])
			if err != nil || amt <= 0 {
				result = "ERR amount"
				break
			}
			if from == to {
				result = "ERR self"
				break
			}
			fromAcc, fromExists := accounts[from]
			toAcc, toExists := accounts[to]
			if !fromExists || !toExists {
				result = "ERR unknown"
				break
			}
			if fromAcc.balance < amt {
				result = "ERR insufficient"
				break
			}
			fromAcc.balance -= amt
			toAcc.balance += amt
			result = "OK"

		case "BALANCE":
			if len(parts) != 2 {
				result = "ERR unknown"
				break
			}
			name := parts[1]
			acc, exists := accounts[name]
			if !exists {
				result = "ERR unknown"
				break
			}
			result = strconv.Itoa(acc.balance)

		default:
			result = "ERR unknown"
		}

		outputLines = append(outputLines, result)
	}

	if err := scanner.Err(); err != nil {
		fmt.Fprintln(os.Stderr, "reading standard input:", err)
		os.Exit(1)
	}

	total := 0
	for _, acc := range accounts {
		total += acc.balance
	}

	for _, line := range outputLines {
		fmt.Println(line)
	}
	fmt.Printf("TOTAL %d\n", total)
}
