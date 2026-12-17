package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
)

type Date struct {
	Year  int
	Month int
	Day   int
}

func (d Date) String() string {
	return fmt.Sprintf("%04d-%02d-%02d", d.Year, d.Month, d.Day)
}

func ParseDate(s string) (Date, error) {
	parts := strings.Split(s, "-")
	if len(parts) != 3 {
		return Date{}, fmt.Errorf("invalid date format")
	}

	year, err := strconv.Atoi(parts[0])
	if err != nil || year < 1 || year > 9999 {
		return Date{}, fmt.Errorf("invalid year")
	}

	month, err := strconv.Atoi(parts[1])
	if err != nil || month < 1 || month > 12 {
		return Date{}, fmt.Errorf("invalid month")
	}

	day, err := strconv.Atoi(parts[2])
	if err != nil || day < 1 || day > daysInMonth(year, month) {
		return Date{}, fmt.Errorf("invalid day")
	}

	return Date{year, month, day}, nil
}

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
		return 0
	}
}

func isLeapYear(year int) bool {
	if year%4 != 0 {
		return false
	}
	if year%100 != 0 {
		return true
	}
	return year%400 == 0
}

func daysSinceEpoch(d Date) int {
	// Calculate days from 0001-01-01 to d
	total := 0
	for y := 1; y < d.Year; y++ {
		total += 365
		if isLeapYear(y) {
			total++
		}
	}
	for m := 1; m < d.Month; m++ {
		total += daysInMonth(d.Year, m)
	}
	total += d.Day - 1
	return total
}

func dateFromDaysSinceEpoch(days int) Date {
	// Binary search for the year
	year := 1
	yearDays := 365
	for {
		nextYear := year + 1
		nextYearDays := 365
		if isLeapYear(nextYear) {
			nextYearDays = 366
		}
		if days < yearDays {
			break
		}
		year = nextYear
		yearDays += nextYearDays
	}

	// Subtract days of the year
	dayOfYear := days - (yearDays - 365 - (366 - 365)*isLeapYear(year))
	if isLeapYear(year) {
		dayOfYear--
	}

	// Find month and day
	month := 1
	for {
		daysInMonth := daysInMonth(year, month)
		if dayOfYear <= daysInMonth {
			break
		}
		dayOfYear -= daysInMonth
		month++
	}

	return Date{year, month, dayOfYear}
}

func addDays(d Date, n int) (Date, error) {
	totalDays := daysSinceEpoch(d) + n
	if totalDays < 0 || totalDays > daysSinceEpoch(Date{9999, 12, 31}) {
		return Date{}, fmt.Errorf("result out of range")
	}
	return dateFromDaysSinceEpoch(totalDays), nil
}

func daysBetween(d1, d2 Date) int {
	return daysSinceEpoch(d1) - daysSinceEpoch(d2)
}

var weekdays = []string{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}

func weekday(d Date) (string, error) {
	days := daysSinceEpoch(d)
	weekdayIndex := (days + 1) % 7 // 0001-01-01 was Monday
	return weekdays[weekdayIndex], nil
}

func processLine(line string) string {
	parts := strings.Fields(line)
	if len(parts) == 0 {
		return ""
	}

	switch parts[0] {
	case "D":
		if len(parts) != 4 || parts[2] != "+" && parts[2] != "-" {
			return "ERR"
		}
		date, err := ParseDate(parts[1])
		if err != nil {
			return "ERR"
		}
		n, err := strconv.Atoi(parts[3])
		if err != nil {
			return "ERR"
		}
		if parts[2] == "-" {
			n = -n
		}
		result, err := addDays(date, n)
		if err != nil {
			return "ERR"
		}
		return result.String()
	case "weekday":
		if len(parts) != 2 {
			return "ERR"
		}
		date, err := ParseDate(parts[1])
		if err != nil {
			return "ERR"
		}
		w, err := weekday(date)
		if err != nil {
			return "ERR"
		}
		return w
	default:
		if len(parts) != 3 || parts[1] != "-" {
			return "ERR"
		}
		d1, err := ParseDate(parts[0])
		if err != nil {
			return "ERR"
		}
		d2, err := ParseDate(parts[2])
		if err != nil {
			return "ERR"
		}
		if d2.Year > d1.Year || (d2.Year == d1.Year && (d2.Month > d1.Month || (d2.Month == d1.Month && d2.Day > d1.Day))) {
			return "ERR"
		}
		return fmt.Sprintf("%d", daysBetween(d1, d2))
	}
}

func main() {
	in := bufio.NewReader(os.Stdin)
	for {
		line, err := in.ReadString('\n')
		if err != nil {
			if err == io.EOF {
				break
			}
			fmt.Println("ERR")
			continue
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		result := processLine(line)
		if result == "" {
			continue
		}
		fmt.Println(result)
	}
}
