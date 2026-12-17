package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func isValidPositiveInt(s string) bool {
	if len(s) == 0 {
		return false
	}
	// No leading zero unless the number is exactly "0", but Q must be positive, so no "0" either.
	// Also no sign characters.
	if s[0] == '0' || s[0] == '+' || s[0] == '-' {
		return false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return false
		}
	}
	// Parse to ensure it fits in int and is positive (though format checks above should suffice for valid ints)
	n, err := strconv.Atoi(s)
	if err != nil || n <= 0 {
		return false
	}
	return true
}

type Order struct {
	SKU     string
	Qty     int64
	Status  string // "reserved", "shipped", "cancelled"
}

type StockInfo struct {
	Total     int64 // total units added
	Reserved  int64 // units currently held by reserved orders
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	stock := make(map[string]*StockInfo)
	orders := make(map[string]*Order)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		tokens := strings.Fields(line)
		if len(tokens) == 0 {
			fmt.Println("ERR bad command")
			continue
		}

		cmd := tokens[0]

		switch cmd {
		case "ADD":
			if len(tokens) != 3 {
				fmt.Println("ERR bad command")
				continue
			}
			sku := tokens[1]
			qStr := tokens[2]
			if !isValidPositiveInt(qStr) {
				fmt.Println("ERR qty")
				continue
			}
			q, _ := strconv.ParseInt(qStr, 10, 64)
			if stock[sku] == nil {
				stock[sku] = &StockInfo{Total: 0, Reserved: 0}
			}
			stock[sku].Total += q
			fmt.Println("OK")

		case "RESERVE":
			if len(tokens) != 4 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := tokens[1]
			sku := tokens[2]
			qStr := tokens[3]

			// Check if order exists already
			if _, exists := orders[orderID]; exists {
				fmt.Println("ERR order exists")
				continue
			}

			// Check quantity validity
			if !isValidPositiveInt(qStr) {
				fmt.Println("ERR qty")
				continue
			}
			q, _ := strconv.ParseInt(qStr, 10, 64)

			// Check SKU existence
			si, ok := stock[sku]
			if !ok {
				fmt.Println("ERR unknown sku")
				continue
			}

			// Check sufficient available stock
			available := si.Total - si.Reserved
			if q > available {
				fmt.Println("ERR insufficient")
				continue
			}

			// Reserve
			si.Reserved += q
			orders[orderID] = &Order{
				SKU:    sku,
				Qty:    q,
				Status: "reserved",
			}
			fmt.Println("OK")

		case "SHIP":
			if len(tokens) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := tokens[1]
			order, exists := orders[orderID]
			if !exists {
				fmt.Println("ERR unknown order")
				continue
			}
			if order.Status != "reserved" {
				fmt.Println("ERR not reserved")
				continue
			}

			// Ship: remove from reserved count, units leave stock (total decreases)
			si := stock[order.SKU]
			si.Reserved -= order.Qty
			si.Total -= order.Qty
			order.Status = "shipped"
			fmt.Println("OK")

		case "CANCEL":
			if len(tokens) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := tokens[1]
			order, exists := orders[orderID]
			if !exists {
				fmt.Println("ERR unknown order")
				continue
			}
			if order.Status != "reserved" {
				fmt.Println("ERR not reserved")
				continue
			}

			// Cancel: release reservation, units become available again
			si := stock[order.SKU]
			si.Reserved -= order.Qty
			order.Status = "cancelled"
			fmt.Println("OK")

		case "STOCK":
			if len(tokens) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			sku := tokens[1]
			si, ok := stock[sku]
			if !ok {
				fmt.Println("ERR unknown sku")
				continue
			}
			available := si.Total - si.Reserved
			reserved := si.Reserved
			fmt.Printf("%d %d\n", available, reserved)

		default:
			fmt.Println("ERR bad command")
		}
	}
}
