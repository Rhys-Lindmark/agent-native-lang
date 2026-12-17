package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

type orderState int

const (
	reserved orderState = iota
	shipped
	cancelled
)

type order struct {
	sku   string
	qty   int
	state orderState
}

func validQty(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	if s[0] == '0' {
		return 0, false
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return 0, false
		}
	}
	n := 0
	for i := 0; i < len(s); i++ {
		n = n*10 + int(s[i]-'0')
	}
	if n <= 0 {
		return 0, false
	}
	return n, true
}

func main() {
	stock := make(map[string]int)      // total units in stock
	held := make(map[string]int)       // units held by reserved orders
	orders := make(map[string]*order)  // order id -> order

	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		tokens := strings.Fields(line)
		cmd := tokens[0]

		switch cmd {
		case "ADD":
			if len(tokens) != 3 {
				fmt.Fprintln(out, "ERR bad command")
				continue
			}
			q, ok := validQty(tokens[2])
			if !ok {
				fmt.Fprintln(out, "ERR qty")
				continue
			}
			stock[tokens[1]] += q
			fmt.Fprintln(out, "OK")

		case "RESERVE":
			if len(tokens) != 4 {
				fmt.Fprintln(out, "ERR bad command")
				continue
			}
			orderID := tokens[1]
			sku := tokens[2]
			if _, exists := orders[orderID]; exists {
				fmt.Fprintln(out, "ERR order exists")
				continue
			}
			q, ok := validQty(tokens[3])
			if !ok {
				fmt.Fprintln(out, "ERR qty")
				continue
			}
			total, known := stock[sku]
			if !known {
				fmt.Fprintln(out, "ERR unknown sku")
				continue
			}
			avail := total - held[sku]
			if q > avail {
				fmt.Fprintln(out, "ERR insufficient")
				continue
			}
			held[sku] += q
			orders[orderID] = &order{sku: sku, qty: q, state: reserved}
			fmt.Fprintln(out, "OK")

		case "SHIP":
			if len(tokens) != 2 {
				fmt.Fprintln(out, "ERR bad command")
				continue
			}
			o, exists := orders[tokens[1]]
			if !exists {
				fmt.Fprintln(out, "ERR unknown order")
				continue
			}
			if o.state != reserved {
				fmt.Fprintln(out, "ERR not reserved")
				continue
			}
			o.state = shipped
			stock[o.sku] -= o.qty
			held[o.sku] -= o.qty
			fmt.Fprintln(out, "OK")

		case "CANCEL":
			if len(tokens) != 2 {
				fmt.Fprintln(out, "ERR bad command")
				continue
			}
			o, exists := orders[tokens[1]]
			if !exists {
				fmt.Fprintln(out, "ERR unknown order")
				continue
			}
			if o.state != reserved {
				fmt.Fprintln(out, "ERR not reserved")
				continue
			}
			o.state = cancelled
			held[o.sku] -= o.qty
			fmt.Fprintln(out, "OK")

		case "STOCK":
			if len(tokens) != 2 {
				fmt.Fprintln(out, "ERR bad command")
				continue
			}
			sku := tokens[1]
			total, known := stock[sku]
			if !known {
				fmt.Fprintln(out, "ERR unknown sku")
				continue
			}
			fmt.Fprintf(out, "%d %d\n", total-held[sku], held[sku])

		default:
			fmt.Fprintln(out, "ERR bad command")
		}
	}
}
