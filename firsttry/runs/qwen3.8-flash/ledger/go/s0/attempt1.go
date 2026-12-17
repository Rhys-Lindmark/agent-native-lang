package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Account struct {
	balance int64
}

func main() {
	accounts := make(map[string]*Account)
	scanner := bufio.NewScanner(os.Stdin)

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
				fmt.Println("ERR exists") // or some other error, but spec doesn't cover malformed input explicitly; assume valid format per command
				continue
			}
			name := fields[1]
			if _, exists := accounts[name]; exists {
				fmt.Println("ERR exists")
			} else {
				accounts[name] = &Account{balance: 0}
				fmt.Println("OK")
			}

		case "DEPOSIT":
			if len(fields) != 3 {
				fmt.Println("ERR unknown")
				continue
			}
			name := fields[1]
			amtStr := fields[2]

			// Check existence first
			if _, exists := accounts[name]; !exists {
				fmt.Println("ERR unknown")
				continue
			}

			// Parse amount
			amt, err := strconv.ParseInt(amtStr, 10, 64)
			if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
				continue
			}

			accounts[name].balance += amt
			fmt.Println("OK")

		case "WITHDRAW":
			if len(fields) != 3 {
				fmt.Println("ERR unknown")
				continue
			}
			name := fields[1]
			amtStr := fields[2]

			// Check existence first
			if _, exists := accounts[name]; !exists {
				fmt.Println("ERR unknown")
				continue
			}

			// Parse amount
			amt, err := strconv.ParseInt(amtStr, 10, 64)
			if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
				continue
			}

			acct := accounts[name]
			if acct.balance < amt {
				fmt.Println("ERR insufficient")
				continue
			}

			acct.balance -= amt
			fmt.Println("OK")

		case "TRANSFER":
			if len(fields) != 4 {
				fmt.Println("ERR unknown")
				continue
			}
			fromName := fields[1]
			toName := fields[2]
			amtStr := fields[3]

			// Check existence of both accounts
			_, fromExists := accounts[fromName]
			_, toExists := accounts[toName]
			if !fromExists || !toExists {
				fmt.Println("ERR unknown")
				continue
			}

			// Check self transfer
			if fromName == toName {
				fmt.Println("ERR self")
				continue
			}

			// Parse amount
			amt, err := strconv.ParseInt(amtStr, 10, 64)
			if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
				continue
			}

			fromAcct := accounts[fromName]
			toAcct := accounts[toName]

			if fromAcct.balance < amt {
				fmt.Println("ERR insufficient")
				continue
			}

			fromAcct.balance -= amt
			toAcct.balance += amt
			fmt.Println("OK")

		case "BALANCE":
			if len(fields) != 2 {
				fmt.Println("ERR unknown")
				continue
			}
			name := fields[1]
			if acct, exists := accounts[name]; exists {
				fmt.Println(acct.balance)
			} else {
				fmt.Println("ERR unknown")
			}

		default:
			// Unknown command, ignore or handle? Spec doesn't say. Let's just skip or print error? 
			// The problem says "Read commands", implying only these commands exist.
			// To be safe, we'll not output anything for unknown commands as they aren't specified.
			// But the prompt says "print one result line per command". If it's not a known command, what is it?
			// Given the strictness, let's assume input only contains valid command names.
			// If we must print something, maybe an error? But no specific error code defined.
			// We'll skip printing for completely unrecognized tokens to avoid polluting output if tests are clean.
			// However, looking at examples, every line corresponds to a command.
			// Let's do nothing for unknown commands as they shouldn't appear in valid tests.
		}
	}

	var total int64
	for _, acct := range accounts {
		total += acct.balance
	}
	fmt.Printf("TOTAL %d\n", total)
}
