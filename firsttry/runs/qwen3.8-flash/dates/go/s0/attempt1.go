package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// isLeapYear returns true if year y is a leap year in the proleptic Gregorian calendar.
func isLeapYear(y int) bool {
	return (y%4 == 0 && y%100 != 0) || (y%400 == 0)
}

// daysInMonth returns the number of days in month m (1-12) of year y.
func daysInMonth(y, m int) int {
	switch m {
	case 1, 3, 5, 7, 8, 10, 12:
		return 31
	case 4, 6, 9, 11:
		return 30
	case 2:
		if isLeapYear(y) {
			return 29
		}
		return 28
	default:
		return -1 // invalid month
	}
}

// isValidDate checks if y-m-d is a valid date in range 0001-01-01 to 9999-12-31.
func isValidDate(y, m, d int) bool {
	if y < 1 || y > 9999 {
		return false
	}
	if m < 1 || m > 12 {
		return false
	}
	dim := daysInMonth(y, m)
	if dim == -1 {
		return false
	}
	if d < 1 || d > dim {
		return false
	}
	return true
}

// parseDate parses a string "YYYY-MM-DD" into year, month, day.
// Returns an error if the format is wrong or the date is invalid.
func parseDate(s string) (int, int, int, error) {
	parts := strings.Split(s, "-")
	if len(parts) != 3 {
		return 0, 0, 0, fmt.Errorf("invalid date format")
	}
	if len(parts[0]) != 4 || len(parts[1]) != 2 || len(parts[2]) != 2 {
		return 0, 0, 0, fmt.Errorf("invalid date length")
	}
	y, err := strconv.Atoi(parts[0])
	if err != nil {
		return 0, 0, 0, fmt.Errorf("invalid year")
	}
	m, err := strconv.Atoi(parts[1])
	if err != nil {
		return 0, 0, 0, fmt.Errorf("invalid month")
	}
	d, err := strconv.Atoi(parts[2])
	if err != nil {
		return 0, 0, 0, fmt.Errorf("invalid day")
	}
	if !isValidDate(y, m, d) {
		return 0, 0, 0, fmt.Errorf("invalid date")
	}
	return y, m, d, nil
}

// dateToDays converts a valid date (y,m,d) to the number of days since 0001-01-01.
// This uses the standard algorithm for Julian Day Number adapted for proleptic Gregorian.
// We compute days from a fixed epoch. Let's use 0001-01-01 as day 0.
func dateToDays(y, m, d int) int64 {
	// Days before this year
	var days int64
	// Count leap years before year y
	// Years from 1 to y-1
	yearCount := int64(y - 1)
	// Each non-leap year has 365 days, each leap year has 366.
	// Total days = 365 * yearCount + number of leap years in [1, y-1]
	numLeaps := yearCount/4 - yearCount/100 + yearCount/400
	days = 365*yearCount + numLeaps

	// Add days for months before m in year y
	for mm := 1; mm < m; mm++ {
		days += int64(daysInMonth(y, mm))
	}

	// Add days d-1 (since day 1 is offset 0)
	days += int64(d - 1)

	return days
}

// daysToDate converts a number of days since 0001-01-01 back to a date.
// Assumes days is within valid range corresponding to dates 0001-01-01 to 9999-12-31.
func daysToDate(days int64) (int, int, int) {
	// Binary search for the year
	low, high := 1, 9999
	var y int
	for low <= high {
		mid := (low + high) / 2
		dMid := dateToDays(mid, 1, 1)
		if dMid <= days {
			y = mid
			low = mid + 1
		} else {
			high = mid - 1
		}
	}

	// Now find the month and day within year y
	daysIntoYear := days - dateToDays(y, 1, 1)
	var m int
	for mm := 1; mm <= 12; mm++ {
		dim := int64(daysInMonth(y, mm))
		if daysIntoYear < dim {
			m = mm
			break
		}
		daysIntoYear -= dim
	}
	d := int(daysIntoYear) + 1

	return y, m, d
}

// formatDate formats y, m, d as YYYY-MM-DD
func formatDate(y, m, d int) string {
	return fmt.Sprintf("%04d-%02d-%02d", y, m, d)
}

// weekdayNames maps day-of-week index (0=Monday, ..., 6=Sunday) to name.
var weekdayNames = []string{
	"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
}

// getWeekday returns the weekday name for a given date.
// We know that 0001-01-01 was a Monday in the proleptic Gregorian calendar? 
// Actually, let's verify: The proleptic Gregorian calendar assigns weekdays continuously.
// A common reference: January 1, 0001 in proleptic Gregorian is a Monday.
// Let's double check with a known date: 2024-01-01 is a Monday according to the example output.
// So if our calculation for 2024-01-01 yields index 0 (Monday), then 0001-01-01 being Monday is consistent.
// Let's compute: days from 0001-01-01 to 2024-01-01.
// If that number mod 7 == 0, then it's Monday.
func getWeekday(y, m, d int) string {
	totalDays := dateToDays(y, m, d)
	// totalDays is days since 0001-01-01 (which is day 0).
	// If 0001-01-01 is Monday, then day % 7 == 0 -> Monday.
	idx := int(totalDays % 7)
	if idx < 0 {
		idx += 7
	}
	return weekdayNames[idx]
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		if strings.TrimSpace(line) == "" {
			continue
		}
		tokens := strings.Fields(line)
		if len(tokens) == 0 {
			fmt.Println("ERR")
			continue
		}

		if tokens[0] == "weekday" {
			if len(tokens) != 2 {
				fmt.Println("ERR")
				continue
			}
			y, m, d, err := parseDate(tokens[1])
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			fmt.Println(getWeekday(y, m, d))
		} else if len(tokens) == 3 {
			op := tokens[1]
			if op == "+" {
				y, m, d, err := parseDate(tokens[0])
				if err != nil {
					fmt.Println("ERR")
					continue
				}
				n, err := strconv.Atoi(tokens[2])
				if err != nil {
					fmt.Println("ERR")
					continue
				}
				totalDays := dateToDays(y, m, d) + int64(n)
				// Check bounds: 0001-01-01 is day 0, 9999-12-31 is last day.
				minDays := dateToDays(1, 1, 1)   // 0
				maxDays := dateToDays(9999, 12, 31)
				if totalDays < minDays || totalDays > maxDays {
					fmt.Println("ERR")
					continue
				}
				ny, nm, nd := daysToDate(totalDays)
				fmt.Println(formatDate(ny, nm, nd))
			} else if op == "-" {
				// D1 - D2
				y1, m1, d1, err := parseDate(tokens[0])
				if err != nil {
					fmt.Println("ERR")
					continue
				}
				y2, m2, d2, err := parseDate(tokens[2])
				if err != nil {
					fmt.Println("ERR")
					continue
				}
				days1 := dateToDays(y1, m1, d1)
				days2 := dateToDays(y2, m2, d2)
				diff := days1 - days2
				fmt.Println(diff)
			} else {
				fmt.Println("ERR")
			}
		} else {
			fmt.Println("ERR")
		}
	}
	os.Exit(0)
}
