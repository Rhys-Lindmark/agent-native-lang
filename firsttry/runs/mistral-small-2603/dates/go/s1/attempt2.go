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

func (d *Date) IsValid() bool {
	if d.Year < 1 || d.Year > 9999 {
		return false
	}
	if d.Month < 1 || d.Month > 12 {
		return false
	}
	if d.Day < 1 {
		return false
	}
	maxDays := []int{0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31}
	if d.Month == 2 {
		if d.Year%4 == 0 && (d.Year%100 != 0 || d.Year%400 == 0) {
			maxDays[2] = 29
		}
	}
	return d.Day <= maxDays[d.Month]
}

func ParseDate(s string) (*Date, error) {
	if len(s) != 10 || s[4] != '-' || s[7] != '-' {
		return nil, fmt.Errorf("invalid format")
	}
	year, err := strconv.Atoi(s[0:4])
	if err != nil {
		return nil, err
	}
	month, err := strconv.Atoi(s[5:7])
	if err != nil {
		return nil, err
	}
	day, err := strconv.Atoi(s[8:10])
	if err != nil {
		return nil, err
	}
	date := &Date{Year: year, Month: month, Day: day}
	if !date.IsValid() {
		return nil, fmt.Errorf("invalid date")
	}
	return date, nil
}

func (d *Date) AddDays(n int) *Date {
	// Convert date to days since epoch (0001-01-01)
	totalDays := d.daysSinceEpoch()
	newTotalDays := totalDays + n
	return epochDaysToDate(newTotalDays)
}

func (d *Date) Weekday() string {
	// 0001-01-01 was a Monday (Zeller's congruence or known fact)
	// Calculate days since 0001-01-01
	days := d.daysSinceEpoch()
	return []string{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}[days%7]
}

func (d *Date) daysSinceEpoch() int {
	// Calculate days from 0001-01-01 to d
	year, month, day := d.Year, d.Month, d.Day
	total := 0

	// Add all years before current
	for y := 1; y < year; y++ {
		if isLeapYear(y) {
			total += 366
		} else {
			total += 365
		}
	}

	// Add all months before current month in current year
	for m := 1; m < month; m++ {
		total += daysInMonth(year, m)
	}

	// Add days
	total += day - 1

	return total
}

func epochDaysToDate(days int) *Date {
	// Binary search for year
	low, high := 1, 10000
	for low < high {
		mid := (low + high) / 2
		if days >= yearToDays(mid) {
			low = mid + 1
		} else {
			high = mid
		}
	}
	year := low - 1
	days -= yearToDays(year)

	// Find month
	month := 1
	for month <= 12 {
		dim := daysInMonth(year, month)
		if days < dim {
			break
		}
		days -= dim
		month++
	}

	return &Date{Year: year, Month: month, Day: days + 1}
}

func yearToDays(year int) int {
	if isLeapYear(year) {
		return 366
	}
	return 365
}

func daysInMonth(year, month int) int {
	switch month {
	case 2:
		if isLeapYear(year) {
			return 29
		}
		return 28
	case 4, 6, 9, 11:
		return 30
	default:
		return 31
	}
}

func isLeapYear(year int) bool {
	return year%4 == 0 && (year%100 != 0 || year%400 == 0)
}

func processLine(line string) string {
	tokens := strings.Fields(line)
	if len(tokens) == 0 {
		return ""
	}

	switch tokens[0] {
	case "weekday":
		if len(tokens) != 2 {
			return "ERR"
		}
		date, err := ParseDate(tokens[1])
		if err != nil {
			return "ERR"
		}
		return date.Weekday()
	default:
		if len(tokens) != 3 {
			return "ERR"
		}
		if tokens[1] != "+" && tokens[1] != "-" {
			return "ERR"
		}
		date, err := ParseDate(tokens[0])
		if err != nil {
			return "ERR"
		}
		if tokens[1] == "+" {
			n, err := strconv.Atoi(tokens[2])
			if err != nil {
				return "ERR"
			}
			newDate := date.AddDays(n)
			return fmt.Sprintf("%04d-%02d-%02d", newDate.Year, newDate.Month, newDate.Day)
		} else {
			date2, err := ParseDate(tokens[2])
			if err != nil {
				return "ERR"
			}
			days1 := date.daysSinceEpoch()
			days2 := date2.daysSinceEpoch()
			return fmt.Sprintf("%d", days1-days2)
		}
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
