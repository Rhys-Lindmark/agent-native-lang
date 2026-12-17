package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// Constants for date calculations
const (
	MinYear = 1
	MaxYear = 9999
)

var daysInMonth = [13]int{0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31}
var weekdays = []string{"Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"}

func isLeap(y int) bool {
	return (y%4 == 0 && y%100 != 0) || (y%400 == 0)
}

// dateToDays converts YYYY-MM-DD to absolute days since 0000-12-31
func dateToDays(y, m, d int) (int, bool) {
	if y < MinYear || y > MaxYear || m < 1 || m > 12 || d < 1 {
		return 0, false
	}
	limit := daysInMonth[m]
	if m == 2 && isLeap(y) {
		limit = 29
	}
	if d > limit {
		return 0, false
	}

	// Days from years
	days := (y-1)*365 + (y-1)/4 - (y-1)/100 + (y-1)/400
	// Days from months
	for i := 1; i < m; i++ {
		days += daysInMonth[i]
		if i == 2 && isLeap(y) {
			days++
		}
	}
	days += d
	return days, true
}

// daysToDate converts absolute days back to YYYY-MM-DD
func daysToDate(totalDays int) (string, bool) {
	if totalDays <= 0 {
		return "", false // Before 0001-01-01
	}

	// Approximate year
	y := totalDays / 365
	// Adjust for leap years
	y = y - (y/4 - y/100 + y/400)
	
	// Refine year
	for {
		yDays, _ := dateToDays(y+1, 1, 1)
		if yDays > totalDays {
			break
		}
		y++
	}
	for {
		yDays, _ := dateToDays(y, 1, 1)
		if yDays > totalDays {
			y--
		} else {
			break
		}
	}

	if y < MinYear || y > MaxYear {
		return "", false
	}

	daysRemaining := totalDays
	yStart, _ := dateToDays(y, 1, 1)
	daysRemaining -= (yStart - 1)

	m := 1
	for {
		limit := daysInMonth[m]
		if m == 2 && isLeap(y) {
			limit = 29
		}
		if daysRemaining <= limit {
			break
		}
		daysRemaining -= limit
		m++
	}
	
	if m > 12 {
		return "", false
	}

	return fmt.Sprintf("%04d-%02d-%02d", y, m, daysRemaining), true
}

func parseDate(s string) (y, m, d int, ok bool) {
	if len(s) != 10 || s[4] != '-' || s[7] != '-' {
		return 0, 0, 0, false
	}
	y, err1 := strconv.Atoi(s[0:4])
	m, err2 := strconv.Atoi(s[5:7])
	d, err3 := strconv.Atoi(s[8:10])
	if err1 != nil || err2 != nil || err3 != nil {
		return 0, 0, 0, false
	}
	return y, m, d, true
}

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

		if parts[0] == "weekday" {
			if len(parts) != 2 {
				fmt.Println("ERR")
				continue
			}
			y, m, d, ok := parseDate(parts[1])
			if !ok {
				fmt.Println("ERR")
				continue
			}
			days, ok := dateToDays(y, m, d)
			if !ok {
				fmt.Println("ERR")
				continue
			}
			// 0001-01-01 was a Monday.
			// Our dateToDays(1,1,1) = 1. 
			// (1 - 1 + 1) % 7 = 1 (Monday)
			// 0=Sun, 1=Mon...
			idx := (days % 7)
			if idx == 0 {
				idx = 0 // Sunday
			} else if idx == 1 {
				idx = 1 // Monday
			}
			// Since 0001-01-01 is Monday, and dateToDays(1,1,1) = 1:
			// (1 + 0) % 7 = 1 (Monday). 
			// Let's verify: 2024-01-01 is Monday.
			// dateToDays(2024, 1, 1) = 738886
			// 738886 % 7 = 1. Correct.
			fmt.Println(weekdays[days%7])
		} else if len(parts) == 3 && parts[1] == "+" {
			y, m, d, ok := parseDate(parts[0])
			if !ok {
				fmt.Println("ERR")
				continue
			}
			days, ok := dateToDays(y, m, d)
			if !ok {
				fmt.Println("ERR")
				continue
			}
			n, err := strconv.Atoi(parts[2])
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			res, ok := daysToDate(days + n)
			if !ok {
				fmt.Println("ERR")
			} else {
				fmt.Println(res)
			}
		} else if len(parts) == 3 && parts[1] == "-" {
			y1, m1, d1, ok1 := parseDate(parts[0])
			y2, m2, d2, ok2 := parseDate(parts[2])
			if !ok1 || !ok2 {
				fmt.Println("ERR")
				continue
			}
			days1, ok1b := dateToDays(y1, m1, d1)
			days2, ok2b := dateToDays(y2, m2, d2)
			if !ok1b || !ok2b {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(days1 - days2)
		} else {
			fmt.Println("ERR")
		}
	}
}

