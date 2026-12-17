package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// Date represents a date in the proleptic Gregorian calendar.
type Date struct {
	Y, M, D int
}

var weekdays = []string{"Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"}

func isLeap(y int) bool {
	return (y%4 == 0 && y%100 != 0) || (y%400 == 0)
}

func daysInMonth(m, y int) int {
	switch m {
	case 4, 6, 9, 11:
		return 30
	case 2:
		if isLeap(y) {
			return 29
		}
		return 28
	default:
		return 31
	}
}

// dateToAbs converts a date to the number of days since 0001-01-01.
func dateToAbs(d Date) int64 {
	y := int64(d.Y)
	m := int64(d.M)
	
	// Use a formula for days since 0001-01-01
	// Based on the standard Gregorian algorithm
	var total int64 = (y - 1) * 365 + (y-1)/4 - (y-1)/100 + (y-1)/400
	
	monthDays := []int{0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31}
	if isLeap(int(y)) {
		monthDays[2] = 29
	}
	
	for i := 1; i < int(m); i++ {
		total += int64(monthDays[i])
	}
	total += int64(d.D) - 1
	return total
}

// absToDate converts days since 0001-01-01 back to a Date.
func absToDate(abs int64) (Date, bool) {
	if abs < 0 {
		return Date{}, false
	}
	
	// Estimate year
	y := int(abs/365) + 1
	// Refine year estimate to avoid overflow/underflow
	for dateToAbs(Date{y + 1, 1, 1}) <= abs {
		y++
	}
	for dateToAbs(Date{y, 1, 1}) > abs {
		y--
	}
	
	daysLeft := int(abs - dateToAbs(Date{y, 1, 1}))
	m := 1
	for {
		dim := daysInMonth(m, y)
		if daysLeft < dim {
			break
		}
		daysLeft -= dim
		m++
	}
	
	res := Date{y, m, daysLeft + 1}
	if res.Y < 1 || res.Y > 9999 {
		return Date{}, false
	}
	return res, true
}

func parseDate(s string) (Date, bool) {
	if len(s) != 10 {
		return Date{}, false
	}
	if s[4] != '-' || s[7] != '-' {
		return Date{}, false
	}
	y, err1 := strconv.Atoi(s[0:4])
	m, err2 := strconv.Atoi(s[5:7])
	d, err3 := strconv.Atoi(s[8:10])
	if err1 != nil || err2 != nil || err3 != nil {
		return Date{}, false
	}
	if y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 || d > daysInMonth(m, y) {
		return Date{}, false
	}
	return Date{y, m, d}, true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		parts := strings.Fields(line)
		if len(parts) != 3 && (len(parts) != 2 && parts[0] != "weekday") {
			fmt.Println("ERR")
			continue
		}

		if parts[0] == "weekday" {
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			d, ok := parseDate(parts[1])
			if !ok {
				fmt.Println("ERR")
				continue
			}
			// 0001-01-01 was a Monday. 
			// dateToAbs(0001-01-01) is 0.
			// (0 + 1) % 7 = 1 (Monday).
			abs := dateToAbs(d)
			wd := (abs + 1) % 7
			fmt.Println(weekdays[wd])
		} else if len(parts) == 3 {
			d1, ok1 := parseDate(parts[0])
			if !ok1 {
				fmt.Println("ERR")
				continue
			}

			if parts[1] == "+" {
				n, err := strconv.ParseInt(parts[2], 10, 64)
				if err != nil {
					fmt.Println("ERR")
					continue
				}
				abs := dateToAbs(d1) + n
				res, ok := absToDate(abs)
				if !ok {
					fmt.Println("ERR")
				} else {
					fmt.Printf("%04d-%02d-%02d\n", res.Y, res.M, res.D)
				}
			} else if parts[1] == "-" {
				d2, ok2 := parseDate(parts[2])
				if !ok2 {
					fmt.Println("ERR")
					continue
				}
				fmt.Println(dateToAbs(d1) - dateToAbs(d2))
			} else {
				fmt.Println("ERR")
			}
		} else {
			fmt.Println("ERR")
		}
	}
}
