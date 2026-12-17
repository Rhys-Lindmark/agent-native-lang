package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	ledger := make(map[string]int)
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
		case "OPEN":
			if len(parts) < 2 {
				continue
			}
			name := parts[1]
			if _, exists := ledger[name]; exists {
				fmt.Println("ERR exists")
			} else {
				ledger[name] = 0
				fmt.Println("OK")
			}

		case "DEPOSIT":
			if len(parts) < 3 {
				continue
			}
			name := parts[1]
			amtStr := parts[2]
			amt, err := strconv.Atoi(amtStr)

			if _, exists := ledger[name]; !exists {
				fmt.Println("ERR unknown")
			} else if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
			} else {
				ledger[name] += amt
				fmt.Println("OK")
			}

		case "WITHDRAW":
			if len(parts) < 3 {
				continue
			}
			name := parts[1]
			amtStr := parts[2]
			amt, err := strconv.Atoi(amtStr)

			if _, exists := ledger[name]; !exists {
				fmt.Println("ERR unknown")
			} else if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
			} else if ledger[name] < amt {
				fmt.Println("ERR insufficient")
			} else {
				ledger[name] -= amt
				fmt.Println("OK")
			}

		case "TRANSFER":
			if len(parts) < 4 {
				continue
			}
			from := parts[1]
			to := parts[2]
			amtStr := parts[3]
			amt, err := strconv.Atoi(amtStr)

			_, fromExists := ledger[from]
			_, toExists := ledger[to]

			if !fromExists || !toExists {
				fmt.Println("ERR unknown")
			} else if from == to {
				fmt.Println("ERR self")
			} else if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
			} else if ledger[from] < amt {
				fmt.Println("ERR insufficient")
			} else {
				ledger[from] -= amt
				ledger[to] += amt
				fmt.Println("OK")
			}

		case "BALANCE":
			if len(parts) < 2 {
				continue
			}
			name := parts[1]
			if bal, exists := ledger[name]; !exists {
				fmt.Println("ERR unknown")
			} else {
				fmt.Println(bal)
			}
		}
	}

	total := 0
	for _, bal := range ledger {
		total += bal
	}
	fmt.Printf("TOTAL %d\n", total)
}
