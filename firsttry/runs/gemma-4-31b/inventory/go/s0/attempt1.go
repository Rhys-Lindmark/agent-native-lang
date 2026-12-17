package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Order struct {
	sku    string
	qty    int
	active bool
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	
	// stock: sku -> total physical units (including reserved)
	stock := make(map[string]int)
	// reserved: sku -> total units currently reserved across all orders
	reserved := make(map[string]int)
	// orders: orderID -> Order details
	orders := make(map[string]*Order)
	// usedOrders: tracks every order ID that has ever been processed (shipped, cancelled, or reserved)
	usedOrders := make(map[string]bool)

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
			orderID, sku, qStr := tokens[1], tokens[2], tokens[3]
			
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

			orders[orderID] = &Order{sku: sku, qty: q, active: true}
			usedOrders[orderID] = true
			reserved[sku] += q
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
			if !order.active {
				fmt.Println("ERR not reserved")
				continue
			}

			// Remove physical stock and the reservation
			stock[order.sku] -= order.qty
			reserved[order.sku] -= order.qty
			order.active = false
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
			if !order.active {
				fmt.Println("ERR not reserved")
				continue
			}

			// Only remove the reservation
			reserved[order.sku] -= order.qty
			order.active = false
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

// validateQty checks if Q is a positive integer without leading zeros or signs.
func validateQty(s string) (int, error) {
	if s == "" {
		return 0, fmt.Errorf("empty")
	}
	// No leading zero or sign
	if s[0] == '0' || s[0] == '+' || s[0] == '-' {
		return 0, fmt.Errorf("invalid format")
	}
	val, err := strconv.Atoi(s)
	if err != nil || val <= 0 {
		return 0, fmt.Errorf("invalid qty")
	}
	return val, nil
}
