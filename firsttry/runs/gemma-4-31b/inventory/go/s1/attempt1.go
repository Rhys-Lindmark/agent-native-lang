package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type order struct {
	sku string
	qty int
}

func main() {
	// stock tracks total units of a SKU currently in the warehouse
	stock := make(map[string]int)
	// reserved tracks units of a SKU held for orders
	reserved := make(map[string]int)
	// orders tracks active reservations
	orders := make(map[string]order)
	// usedOrders tracks all order IDs that have ever been used
	usedOrders := make(map[string]bool)

	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		tokens := strings.Fields(line)
		if len(tokens) == 0 {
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
			q, err := validateQty(qStr)
			if err != nil {
				fmt.Println("ERR qty")
				continue
			}
			stock[sku] += q
			fmt.Println("OK")

		case "RESERVE":
			if len(tokens) != 4 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := tokens[1]
			sku := tokens[2]
			qStr := tokens[3]

			if usedOrders[orderID] {
				fmt.Println("ERR order exists")
				continue
			}

			q, err := validateQty(qStr)
			if err != nil {
				fmt.Println("ERR qty")
				continue
			}

			if _, exists := stock[sku]; !exists {
				fmt.Println("ERR unknown sku")
				continue
			}

			available := stock[sku] - reserved[sku]
			if q > available {
				fmt.Println("ERR insufficient")
				continue
			}

			orders[orderID] = order{sku: sku, qty: q}
			usedOrders[orderID] = true
			reserved[sku] += q
			fmt.Println("OK")

		case "SHIP":
			if len(tokens) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := tokens[1]
			if !usedOrders[orderID] {
				fmt.Println("ERR unknown order")
				continue
			}
			res, exists := orders[orderID]
			if !exists {
				fmt.Println("ERR not reserved")
				continue
			}

			stock[res.sku] -= res.qty
			reserved[res.sku] -= res.qty
			delete(orders, orderID)
			fmt.Println("OK")

		case "CANCEL":
			if len(tokens) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := tokens[1]
			if !usedOrders[orderID] {
				fmt.Println("ERR unknown order")
				continue
			}
			res, exists := orders[orderID]
			if !exists {
				fmt.Println("ERR not reserved")
				continue
			}

			reserved[res.sku] -= res.qty
			delete(orders, orderID)
			fmt.Println("OK")

		case "STOCK":
			if len(tokens) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			sku := tokens[1]
			if _, exists := stock[sku]; !exists {
				fmt.Println("ERR unknown sku")
				continue
			}
			available := stock[sku] - reserved[sku]
			fmt.Printf("%d %d\n", available, reserved[sku])

		default:
			fmt.Println("ERR bad command")
		}
	}
}

func validateQty(s string) (int, error) {
	if s == "" {
		return 0, fmt.Errorf("empty")
	}
	// No leading zeros or signs
	if s[0] == '0' || s[0] == '+' || s[0] == '-' {
		return 0, fmt.Errorf("invalid format")
	}
	val, err := strconv.Atoi(s)
	if err != nil || val <= 0 {
		return 0, fmt.Errorf("invalid qty")
	}
	return val, nil
}
