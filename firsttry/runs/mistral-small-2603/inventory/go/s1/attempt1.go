package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Order struct {
	SKU     string
	Quantity int
	Shipped bool
}

var stock = make(map[string]int)
var orders = make(map[string]*Order)

func main() {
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
		case "ADD":
			if len(parts) != 3 {
				fmt.Println("ERR bad command")
				continue
			}
			sku := parts[1]
			q, err := strconv.Atoi(parts[2])
			if err != nil || parts[2][0] == '-' || parts[2][0] == '0' || len(parts[2]) > 1 && parts[2][0] == '0' {
				fmt.Println("ERR qty")
				continue
			}
			if q <= 0 {
				fmt.Println("ERR qty")
				continue
			}
			stock[sku] += q
			fmt.Println("OK")

		case "RESERVE":
			if len(parts) != 4 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := parts[1]
			sku := parts[2]
			q, err := strconv.Atoi(parts[3])
			if err != nil || parts[3][0] == '-' || parts[3][0] == '0' || len(parts[3]) > 1 && parts[3][0] == '0' {
				fmt.Println("ERR qty")
				continue
			}
			if q <= 0 {
				fmt.Println("ERR qty")
				continue
			}

			if _, exists := orders[orderID]; exists {
				fmt.Println("ERR order exists")
				continue
			}

			if _, exists := stock[sku]; !exists {
				fmt.Println("ERR unknown sku")
				continue
			}

			if available := stock[sku] - reservedForSKU(sku); available < q {
				fmt.Println("ERR insufficient")
				continue
			}

			orders[orderID] = &Order{SKU: sku, Quantity: q, Shipped: false}
			fmt.Println("OK")

		case "SHIP":
			if len(parts) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := parts[1]
			order, exists := orders[orderID]
			if !exists {
				fmt.Println("ERR unknown order")
				continue
			}
			if order.Shipped {
				fmt.Println("ERR not reserved")
				continue
			}
			order.Shipped = true
			stock[order.SKU] -= order.Quantity
			fmt.Println("OK")

		case "CANCEL":
			if len(parts) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			orderID := parts[1]
			order, exists := orders[orderID]
			if !exists {
				fmt.Println("ERR unknown order")
				continue
			}
			if order.Shipped {
				fmt.Println("ERR not reserved")
				continue
			}
			stock[order.SKU] += order.Quantity
			delete(orders, orderID)
			fmt.Println("OK")

		case "STOCK":
			if len(parts) != 2 {
				fmt.Println("ERR bad command")
				continue
			}
			sku := parts[1]
			if _, exists := stock[sku]; !exists {
				fmt.Println("ERR unknown sku")
				continue
			}
			reserved := reservedForSKU(sku)
			fmt.Printf("%d %d\n", stock[sku]-reserved, reserved)

		default:
			fmt.Println("ERR bad command")
		}
	}
}

func reservedForSKU(sku string) int {
	reserved := 0
	for _, order := range orders {
		if order.SKU == sku && !order.Shipped {
			reserved += order.Quantity
		}
	}
	return reserved
}
