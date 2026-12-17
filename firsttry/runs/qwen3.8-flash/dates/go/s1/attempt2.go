package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

// isLeapYear returns true if the given year is a leap year in the proleptic Gregorian calendar.
func isLeapYear(year int) bool {
	if year%400 == 0 {
		return true
	}
	if year%100 == 0 {
		return false
	}
	if year%4 == 0 {
		return true
	}
	return false
}

// daysInMonth returns the number of days in the given month of the given year.
func daysInMonth(year, month int) int {
	switch month {
	case 1, 3, 5, 7, 8, 10, 12:
		return 31
	case 4, 6, 9, 11:
		return 30
	case 2:
		if isLeapYear(year) {
			return 29
		}
		return 28
	default:
		return -1 // invalid month
	}
}

// isValidDate checks if the given year, month, day form a valid date in range 0001-01-01 to 9999-12-31.
func isValidDate(year, month, day int) bool {
	if year < 1 || year > 9999 {
		return false
	}
	if month < 1 || month > 12 {
		return false
	}
	if day < 1 || day > daysInMonth(year, month) {
		return false
	}
	return true
}

// parseDate parses a string in YYYY-MM-DD format and returns year, month, day.
// Returns error if parsing fails or date is invalid.
func parseDate(s string) (int, int, int, error) {
	if len(s) != 10 {
		return 0, 0, 0, fmt.Errorf("invalid date format")
	}
	if s[4] != '-' || s[7] != '-' {
		return 0, 0, 0, fmt.Errorf("invalid date format")
	}
	yearStr := s[0:4]
	monthStr := s[5:7]
	dayStr := s[8:10]

	year, err := strconv.Atoi(yearStr)
	if err != nil {
		return 0, 0, 0, fmt.Errorf("invalid year")
	}
	month, err := strconv.Atoi(monthStr)
	if err != nil {
		return 0, 0, 0, fmt.Errorf("invalid month")
	}
	day, err := strconv.Atoi(dayStr)
	if err != nil {
		return 0, 0, 0, fmt.Errorf("invalid day")
	}

	if !isValidDate(year, month, day) {
		return 0, 0, 0, fmt.Errorf("invalid date")
	}

	return year, month, day, nil
}

// dateToDays converts a date (year, month, day) to the number of days since 0001-01-01 (which is day 0).
func dateToDays(year, month, day int) int {
	// Calculate days from years before current year
	days := 0
	for y := 1; y < year; y++ {
		if isLeapYear(y) {
			days += 366
		} else {
			days += 365
		}
	}
	// Calculate days from months before current month in current year
	for m := 1; m < month; m++ {
		days += daysInMonth(year, m)
	}
	// Add days in current month (day 1 means 0 extra days)
	days += day - 1
	return days
}

// daysToDate converts a number of days since 0001-01-01 back to a date.
// Assumes days >= 0 and result is within valid range.
func daysToDate(days int) (int, int, int) {
	year := 1
	for {
		var daysInYear int
		if isLeapYear(year) {
			daysInYear = 366
		} else {
			daysInYear = 365
		}
		if days < daysInYear {
			break
		}
		days -= daysInYear
		year++
	}
	month := 1
	for {
		dim := daysInMonth(year, month)
		if days < dim {
			break
		}
		days -= dim
		month++
	}
	day := days + 1
	return year, month, day
}

// weekdayFromDays calculates the weekday name for a given number of days since 0001-01-01.
// 0001-01-01 was a Monday. So day 0 -> Monday.
func weekdayFromDays(days int) string {
	weekdays := []string{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}
	index := days % 7
	if index < 0 {
		index += 7
	}
	return weekdays[index]
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		tokens := strings.Fields(line)
		
		// Check for specific query formats based on token count and content
		if len(tokens) == 3 {
			op := tokens[1]
			switch op {
			case "+":
				// D + N
				dateStr := tokens[0]
				nStr := tokens[2]

				year, month, day, err := parseDate(dateStr)
				if err != nil {
					fmt.Println("ERR")
					continue
				}

				n, err := strconv.Atoi(nStr)
				if err != nil {
					fmt.Println("ERR")
					continue
				}

				days := dateToDays(year, month, day)
				newDays := days + n

				// Check if newDays results in a date outside 0001-01-01 to 9999-12-31
				// 0001-01-01 is day 0
				// 9999-12-31 needs to be computed
				maxDays := dateToDays(9999, 12, 31)
				if newDays < 0 || newDays > maxDays {
					fmt.Println("ERR")
					continue
				}

				y2, m2, d2 := daysToDate(newDays)
				if !isValidDate(y2, m2, d2) {
					fmt.Println("ERR")
					continue
				}
				fmt.Printf("%04d-%02d-%02d\n", y2, m2, d2)

			case "-":
				// D1 - D2
				d1Str := tokens[0]
				d2Str := tokens[2]

				y1, m1, d1, err1 := parseDate(d1Str)
				if err1 != nil {
					fmt.Println("ERR")
					continue
				}
				y2, m2, d2, err2 := parseDate(d2Str)
				if err2 != nil {
					fmt.Println("ERR")
					continue
				}

				days1 := dateToDays(y1, m1, d1)
				days2 := dateToDays(y2, m2, d2)
				diff := days1 - days2
				fmt.Println(diff)

			default:
				fmt.Println("ERR")
			}
		} else if len(tokens) == 2 && tokens[0] == "weekday" {
			// weekday D
			dateStr := tokens[1]
			year, month, day, err := parseDate(dateStr)
			if err != nil {
				fmt.Println("ERR")
				continue
			}
			days := dateToDays(year, month, day)
			w := weekdayFromDays(days)
			fmt.Println(w)
		} else {
			fmt.Println("ERR")
		}
	}
	os.Exit(0)
}
