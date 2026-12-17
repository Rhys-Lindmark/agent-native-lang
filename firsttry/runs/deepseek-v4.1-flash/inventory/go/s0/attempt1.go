package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func validQty(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	if s[0] == '0' || s[0] == '+' || s[0] == '-' {
		return 0, false
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return 0, false
		}
	}
	n, err := strconv.Atoi(s)
	if err != nil || n <= 0 {
		return 0, false
	}
	return n, true
}

type orderState int

const (
	reserved orderState = iota
	shipped
	cancelled
)

type order struct {
	sku  string
	qty  int
	state orderState
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)

	stock := make(map[string]int)
	held := make(map[string]int)
	orders := make(map[string]*order)

	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		fields := strings.Fields(line)
		if len(fields) == 0 {
			continue
		}

		cmd := fields[0]
		switch cmd {
		case "ADD":
			if len(fields) != 3 {
				fmt.Fprintln(writer, "ERR bad command")
				continue
			}
			q, ok := validQty(fields[2])
			if !ok {
				fmt.Fprintln(writer, "ERR qty")
				continue
			}
			stock[fields[1]] += q
			fmt.Fprintln(writer, "OK")
		case "RESERVE":
			if len(fields) != 4 {
				fmt.Fprintln(writer, "ERR bad command")
				continue
			}
			id := fields[1]
			sku := fields[2]
			qStr := fields[3]
			if _, exists := orders[id]; exists {
				fmt.Fprintln(writer, "ERR order exists")
				continue
			}
			q, ok := validQty(qStr)
			if !ok {
				fmt.Fprintln(writer, "ERR qty")
				continue
			}
			total, known := stock[sku]
			if !known {
				fmt.Fprintln(writer, "ERR unknown sku")
				continue
			}
			avail := total - held[sku]
			if q > avail {
				fmt.Fprintln(writer, "ERR insufficient")
				continue
			}
			orders[id] = &order{sku: sku, qty: q, state: reserved}
			held[sku] += q
			fmt.Fprintln(writer, "OK")
		case "SHIP":
			if len(fields) != 2 {
				fmt.Fprintln(writer, "ERR bad command")
				continue
			}
			id := fields[1]
			o, exists := orders[id]
			if !exists {
				fmt.Fprintln(writer, "ERR unknown order")
				continue
			}
			if o.state != reserved {
				fmt.Fprintln(writer, "ERR not reserved")
				continue
			}
			o.state = shipped
			stock[o.sku] -= o.qty
			held[o.sku] -= o.qty
			fmt.Fprintln(writer, "OK")
		case "CANCEL":
			if len(fields) != 2 {
				fmt.Fprintln(writer, "ERR bad command")
				continue
			}
			id := fields[1]
			o, exists := orders[id]
			if !exists {
				fmt.Fprintln(writer, "ERR unknown order")
				continue
			}
			if o.state != reserved {
				fmt.Fprintln(writer, "ERR not reserved")
				continue
			}
			o.state = cancelled
			held[o.sku] -= o.qty
			fmt.Fprintln(writer, "OK")
		case "STOCK":
			if len(fields) != 2 {
				fmt.Fprintln(writer, "ERR bad command")
				continue
			}
			sku := fields[1]
			total, known := stock[sku]
			if !known {
				fmt.Fprintln(writer, "ERR unknown sku")
				continue
			}
			fmt.Fprintf(writer, "%d %d\n", total-held[sku], held[sku])
		default:
			fmt.Fprintln(writer, "ERR bad command")
		}
	}
}
