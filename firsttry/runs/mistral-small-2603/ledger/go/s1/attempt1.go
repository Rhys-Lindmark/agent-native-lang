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
	total := 0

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
		var output string

		switch cmd {
		case "OPEN":
			if len(parts) != 2 {
				output = "ERR amount" // Since we expect exactly 2 parts
				break
			}
			name := parts[1]
			if _, exists := accounts[name]; exists {
				output = "ERR exists"
			} else {
				accounts[name] = &Account{name: name, balance: 0}
				output = "OK"
			}

		case "DEPOSIT":
			if len(parts) != 3 {
				output = "ERR amount"
				break
			}
			name := parts[1]
			amt, err := strconv.Atoi(parts[2])
			if err != nil || amt <= 0 {
				output = "ERR amount"
				break
			}
			acc, exists := accounts[name]
			if !exists {
				output = "ERR unknown"
				break
			}
			acc.balance += amt
			output = "OK"

		case "WITHDRAW":
			if len(parts) != 3 {
				output = "ERR amount"
				break
			}
			name := parts[1]
			amt, err := strconv.Atoi(parts[2])
			if err != nil || amt <= 0 {
				output = "ERR amount"
				break
			}
			acc, exists := accounts[name]
			if !exists {
				output = "ERR unknown"
				break
			}
			if acc.balance < amt {
				output = "ERR insufficient"
				break
			}
			acc.balance -= amt
			output = "OK"

		case "TRANSFER":
			if len(parts) != 4 {
				output = "ERR amount"
				break
			}
			from := parts[1]
			to := parts[2]
			amt, err := strconv.Atoi(parts[3])
			if err != nil || amt <= 0 {
				output = "ERR amount"
				break
			}
			if from == to {
				output = "ERR self"
				break
			}
			fromAcc, fromExists := accounts[from]
			toAcc, toExists := accounts[to]
			if !fromExists || !toExists {
				output = "ERR unknown"
				break
			}
			if fromAcc.balance < amt {
				output = "ERR insufficient"
				break
			}
			fromAcc.balance -= amt
			toAcc.balance += amt
			output = "OK"

		case "BALANCE":
			if len(parts) != 2 {
				output = "ERR amount"
				break
			}
			name := parts[1]
			acc, exists := accounts[name]
			if !exists {
				output = "ERR unknown"
				break
			}
			output = strconv.Itoa(acc.balance)

		default:
			output = "ERR unknown"
		}

		if output == "" {
			output = "ERR amount" // Default error for malformed commands
		}

		fmt.Println(output)

		// Update total for successful operations
		if cmd == "OPEN" && output == "OK" {
			continue // New account has balance 0, no need to adjust total
		}
		if cmd == "DEPOSIT" && output == "OK" {
			name := parts[1]
			amt, _ := strconv.Atoi(parts[2])
			total += amt
		}
		if cmd == "WITHDRAW" && output == "OK" {
			name := parts[1]
			amt, _ := strconv.Atoi(parts[2])
			total -= amt
		}
		if cmd == "TRANSFER" && output == "OK" {
			amt, _ := strconv.Atoi(parts[3])
			// Transfer doesn't change total, so we don't adjust it
		}
		if cmd == "BALANCE" && output != "ERR" {
			// No change to total for BALANCE command
		}
	}

	if err := scanner.Err(); err != nil {
		fmt.Fprintln(os.Stderr, "reading standard input:", err)
	}

	// Calculate total balance (in case we missed any updates)
	calculatedTotal := 0
	for _, acc := range accounts {
		calculatedTotal += acc.balance
	}
	fmt.Printf("TOTAL %d\n", calculatedTotal)
}
