package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// Order represents a reservation order
type Order struct {
	SKU     string
	Qty     int64
	Status  string // "reserved", "shipped", "cancelled"
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	
	// stock: sku -> total added units
	stock := make(map[string]int64)
	// orders: orderID -> *Order
	orders := make(map[string]*Order)
	// reservedBySKU: sku -> sum of qty for all currently reserved orders
	reservedBySKU := make(map[string]int64)
	// usedOrderIDs: set of order IDs that have been used (even if cancelled/shipped)
	usedOrderIDs := make(map[string]bool)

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
			
			// Validate Q: positive integer, no leading zero, no sign
			q, err := parsePositiveInt(qStr)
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
			
			// Check if order ID already used
			if usedOrderIDs[orderID] {
				fmt.Println("ERR order exists")
				continue
			}
			
			// Validate Q
			q, err := parsePositiveInt(qStr)
			if err != nil {
				fmt.Println("ERR qty")
				continue
			}
			
			// Check if SKU exists (was ever added)
			if _, ok := stock[sku]; !ok {
				fmt.Println("ERR unknown sku")
				continue
			}
			
			// Check availability: available = stock - reserved
			available := stock[sku] - reservedBySKU[sku]
			if q > available {
				fmt.Println("ERR insufficient")
				continue
			}
			
			// Create the order
			orders[orderID] = &Order{
				SKU:    sku,
				Qty:    q,
				Status: "reserved",
			}
			usedOrderIDs[orderID] = true
			reservedBySKU[sku] += q
			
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
			
			// Ship: units leave stock, reduce reserved count
			order.Status = "shipped"
			stock[order.SKU] -= order.Qty
			reservedBySKU[order.SKU] -= order.Qty
			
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
			
			// Cancel: units become available again, reduce reserved count
			// Note: Stock is NOT reduced on cancel because they were never shipped.
			// The units return to "available" status simply by removing them from "reserved".
			order.Status = "cancelled"
			reservedBySKU[order.SKU] -= order.Qty
			
			fmt.Println("OK")
			
		case "STOCK":
			if len(tokens) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			sku := tokens[1]
			
			totalStock, exists := stock[sku]
			if !exists {
				fmt.Println("ERR unknown sku")
				continue
			}
			
			reserved := reservedBySKU[sku]
			available := totalStock - reserved
			
			fmt.Printf("%d %d\n", available, reserved)
			
		default:
			fmt.Println("ERR bad command")
		}
	}
}

// parsePositiveInt parses a string as a positive integer with no leading zeros and no sign.
// Returns an error if invalid.
func parsePositiveInt(s string) (int64, error) {
	if len(s) == 0 {
		return 0, fmt.Errorf("empty string")
	}
	
	// No sign allowed
	if s[0] == '+' || s[0] == '-' {
		return 0, fmt.Errorf("sign not allowed")
	}
	
	// No leading zero unless it's just "0" (but 0 is not positive)
	if len(s) > 1 && s[0] == '0' {
		return 0, fmt.Errorf("leading zero not allowed")
	}
	
	// Must be all digits
	for _, c := range s {
		if c < '0' || c > '9' {
			return 0, fmt.Errorf("non-digit character")
		}
	}
	
	n, err := strconv.ParseInt(s, 10, 64)
	if err != nil {
		return 0, err
	}
	
	if n <= 0 {
		return 0, fmt.Errorf("must be positive")
	}
	
	return n, nil
}
