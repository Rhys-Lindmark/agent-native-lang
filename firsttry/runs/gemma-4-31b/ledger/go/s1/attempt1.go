package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	accounts := make(map[string]int)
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
			if _, exists := accounts[name]; exists {
				fmt.Println("ERR exists")
			} else {
				accounts[name] = 0
				fmt.Println("OK")
			}

		case "DEPOSIT":
			if len(parts) < 3 {
				continue
			}
			name, amtStr := parts[1], parts[2]
			amt, err := strconv.Atoi(amtStr)
			if _, exists := accounts[name]; !exists {
				fmt.Println("ERR unknown")
			} else if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
			} else {
				accounts[name] += amt
				fmt.Println("OK")
			}

		case "WITHDRAW":
			if len(parts) < 3 {
				continue
			}
			name, amtStr := parts[1], parts[2]
			amt, err := strconv.Atoi(amtStr)
			if _, exists := accounts[name]; !exists {
				fmt.Println("ERR unknown")
			} else if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
			} else if accounts[name] < amt {
				fmt.Println("ERR insufficient")
			} else {
				accounts[name] -= amt
				fmt.Println("OK")
			}

		case "TRANSFER":
			if len(parts) < 4 {
				continue
			}
			from, to, amtStr := parts[1], parts[2], parts[3]
			amt, err := strconv.Atoi(amtStr)
			
			_, fromExists := accounts[from]
			_, toExists := accounts[to]

			if !fromExists || !toExists {
				fmt.Println("ERR unknown")
			} else if from == to {
				fmt.Println("ERR self")
			} else if err != nil || amt <= 0 {
				fmt.Println("ERR amount")
			} else if accounts[from] < amt {
				fmt.Println("ERR insufficient")
			} else {
				accounts[from] -= amt
				accounts[to] += amt
				fmt.Println("OK")
			}

		case "BALANCE":
			if len(parts) < 2 {
				continue
			}
			name := parts[1]
			if bal, exists := accounts[name]; exists {
				fmt.Println(bal)
			} else {
				fmt.Println("ERR unknown")
			}
		}
	}

	var total int
	for _, bal := range accounts {
		total += bal
	}
	fmt.Printf("TOTAL %d\n", total)
}
