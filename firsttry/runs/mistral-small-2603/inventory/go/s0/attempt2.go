package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type OrderState int

const (
	OrderUnknown OrderState = iota
	OrderReserved
	OrderShipped
	OrderCancelled
)

type Warehouse struct {
	stock     map[string]int
	orders    map[string]OrderState
	reserves  map[string]map[string]int // order -> sku -> quantity
}

func NewWarehouse() *Warehouse {
	return &Warehouse{
		stock:    make(map[string]int),
		orders:   make(map[string]OrderState),
		reserves: make(map[string]map[string]int),
	}
}

func (w *Warehouse) Add(sku string, qty int) error {
	if qty <= 0 {
		return fmt.Errorf("qty")
	}
	w.stock[sku] += qty
	return nil
}

func (w *Warehouse) Reserve(order, sku string, qty int) error {
	if _, exists := w.orders[order]; exists {
		return fmt.Errorf("order exists")
	}
	if qty <= 0 {
		return fmt.Errorf("qty")
	}
	if _, exists := w.stock[sku]; !exists {
		return fmt.Errorf("unknown sku")
	}
	if w.stock[sku] < qty {
		return fmt.Errorf("insufficient")
	}

	w.orders[order] = OrderReserved
	if _, ok := w.reserves[order]; !ok {
		w.reserves[order] = make(map[string]int)
	}
	w.reserves[order][sku] += qty
	w.stock[sku] -= qty
	return nil
}

func (w *Warehouse) Ship(order string) error {
	state, exists := w.orders[order]
	if !exists {
		return fmt.Errorf("unknown order")
	}
	if state != OrderReserved {
		return fmt.Errorf("not reserved")
	}

	delete(w.orders, order)
	delete(w.reserves, order)
	return nil
}

func (w *Warehouse) Cancel(order string) error {
	state, exists := w.orders[order]
	if !exists {
		return fmt.Errorf("unknown order")
	}
	if state != OrderReserved {
		return fmt.Errorf("not reserved")
	}

	reserved := w.reserves[order]
	for sku, qty := range reserved {
		w.stock[sku] += qty
		delete(w.reserves[order], sku)
	}
	delete(w.orders, order)
	delete(w.reserves, order)
	return nil
}

func (w *Warehouse) Stock(sku string) (int, int, error) {
	if _, exists := w.stock[sku]; !exists {
		return 0, 0, fmt.Errorf("unknown sku")
	}

	reserved := 0
	for order, skus := range w.reserves {
		if w.orders[order] == OrderReserved {
			if qty, ok := skus[sku]; ok {
				reserved += qty
			}
		}
	}

	available := w.stock[sku] - reserved
	if available < 0 {
		available = 0
	}
	return available, reserved, nil
}

func main() {
	wh := NewWarehouse()
	scanner := bufio.NewScanner(os.Stdin)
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
		var err error
		var out string

		switch cmd {
		case "ADD":
			if len(tokens) != 3 {
				err = fmt.Errorf("bad command")
				break
			}
			sku := tokens[1]
			qty, e := strconv.Atoi(tokens[2])
			if e != nil || qty <= 0 {
				err = fmt.Errorf("qty")
				break
			}
			err = wh.Add(sku, qty)

		case "RESERVE":
			if len(tokens) != 4 {
				err = fmt.Errorf("bad command")
				break
			}
			order := tokens[1]
			sku := tokens[2]
			qty, e := strconv.Atoi(tokens[3])
			if e != nil || qty <= 0 {
				err = fmt.Errorf("qty")
				break
			}
			err = wh.Reserve(order, sku, qty)

		case "SHIP":
			if len(tokens) != 2 {
				err = fmt.Errorf("bad command")
				break
			}
			order := tokens[1]
			err = wh.Ship(order)

		case "CANCEL":
			if len(tokens) != 2 {
				err = fmt.Errorf("bad command")
				break
			}
			order := tokens[1]
			err = wh.Cancel(order)

		case "STOCK":
			if len(tokens) != 2 {
				err = fmt.Errorf("bad command")
				break
			}
			sku := tokens[1]
			avail, res, e := wh.Stock(sku)
			if e != nil {
				err = e
				break
			}
			out = fmt.Sprintf("%d %d", avail, res)

		default:
			err = fmt.Errorf("bad command")
		}

		if err != nil {
			fmt.Println("ERR", err)
		} else if out == "" {
			fmt.Println("OK")
		} else {
			fmt.Println(out)
		}
	}
	if err := scanner.Err(); err != nil {
		os.Exit(1)
	}
}
