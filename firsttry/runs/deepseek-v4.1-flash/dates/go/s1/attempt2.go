package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func isLeap(y int) bool {
	return y%4 == 0 && (y%100 != 0 || y%400 == 0)
}

func daysInMonth(y, m int) int {
	switch m {
	case 1, 3, 5, 7, 8, 10, 12:
		return 31
	case 4, 6, 9, 11:
		return 30
	case 2:
		if isLeap(y) {
			return 29
		}
		return 28
	}
	return 0
}

// daysFromCivil returns the number of days since 0001-01-01 (which is day 0).
// Uses Howard Hinnant's algorithm (days since 1970-01-01) then shifts.
func daysFromCivil(y, m, d int) int {
	yy := y
	if m <= 2 {
		yy--
	}
	var era int
	if yy >= 0 {
		era = yy / 400
	} else {
		era = (yy - 399) / 400
	}
	yoe := yy - era*400 // [0, 399]
	var mp int
	if m > 2 {
		mp = m - 3
	} else {
		mp = m + 9
	}
	doy := (153*mp+2)/5 + d - 1
	doe := yoe*365 + yoe/4 - yoe/100 + doy
	// era*146097 + doe is days since 0000-03-01 (Hinnant's base);
	// subtracting 719468 gives days since 1970-01-01.
	// Adding 719162 gives days since 0001-01-01.
	return era*146097 + doe - 719468 + 719162
}

// civilFromDays converts day count (0 = 0001-01-01) back to Y/M/D.
func civilFromDays(z int) (int, int, int) {
	// Shift back to Hinnant's epoch (days since 1970-01-01).
	z = z - 719162
	z += 719468
	var era int
	if z >= 0 {
		era = z / 146097
	} else {
		era = (z - 146096) / 146097
	}
	doe := z - era*146097
	yoe := (doe - doe/1460 + doe/36524 - doe/146096) / 365
	y := yoe + era*400
	doy := doe - (365*yoe + yoe/4 - yoe/100)
	mp := (5*doy + 2) / 153
	d := doy - (153*mp+2)/5 + 1
	var m int
	if mp < 10 {
		m = mp + 3
	} else {
		m = mp - 9
	}
	if m <= 2 {
		y++
	}
	return y, m, d
}

// parseDate parses YYYY-MM-DD exactly and validates.
func parseDate(s string) (int, int, int, bool) {
	if len(s) != 10 {
		return 0, 0, 0, false
	}
	if s[4] != '-' || s[7] != '-' {
		return 0, 0, 0, false
	}
	for i := 0; i < 10; i++ {
		if i == 4 || i == 7 {
			continue
		}
		if s[i] < '0' || s[i] > '9' {
			return 0, 0, 0, false
		}
	}
	y, err1 := strconv.Atoi(s[0:4])
	m, err2 := strconv.Atoi(s[5:7])
	d, err3 := strconv.Atoi(s[8:10])
	if err1 != nil || err2 != nil || err3 != nil {
		return 0, 0, 0, false
	}
	if y < 1 || y > 9999 {
		return 0, 0, 0, false
	}
	if m < 1 || m > 12 {
		return 0, 0, 0, false
	}
	if d < 1 || d > daysInMonth(y, m) {
		return 0, 0, 0, false
	}
	return y, m, d, true
}

func formatDate(y, m, d int) string {
	return fmt.Sprintf("%04d-%02d-%02d", y, m, d)
}

// parseInteger parses an optional-sign integer strictly.
func parseInteger(s string) (int, bool) {
	if len(s) == 0 {
		return 0, false
	}
	i := 0
	if s[0] == '+' || s[0] == '-' {
		i = 1
		if len(s) == 1 {
			return 0, false
		}
	}
	for ; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return 0, false
		}
	}
	n, err := strconv.Atoi(s)
	if err != nil {
		return 0, false
	}
	return n, true
}

var weekdayNames = []string{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}

func main() {
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1024*1024), 1024*1024)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	const minDay = 0      // 0001-01-01
	const maxDay = 3652058 // 9999-12-31

	for in.Scan() {
		line := in.Text()
		trimmed := strings.TrimSpace(line)
		if trimmed == "" {
			continue
		}
		fields := strings.Split(line, " ")
		valid := true
		for _, f := range fields {
			if f == "" {
				valid = false
				break
			}
		}
		if !valid {
			fmt.Fprintln(out, "ERR")
			continue
		}

		if len(fields) == 3 && fields[1] == "+" {
			y, m, d, ok := parseDate(fields[0])
			if !ok {
				fmt.Fprintln(out, "ERR")
				continue
			}
			n, ok2 := parseInteger(fields[2])
			if !ok2 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			base := daysFromCivil(y, m, d)
			res := base + n
			if res < minDay || res > maxDay {
				fmt.Fprintln(out, "ERR")
				continue
			}
			ry, rm, rd := civilFromDays(res)
			fmt.Fprintln(out, formatDate(ry, rm, rd))
		} else if len(fields) == 3 && fields[1] == "-" {
			y1, m1, d1, ok1 := parseDate(fields[0])
			y2, m2, d2, ok2 := parseDate(fields[2])
			if !ok1 || !ok2 {
				fmt.Fprintln(out, "ERR")
				continue
			}
			diff := daysFromCivil(y1, m1, d1) - daysFromCivil(y2, m2, d2)
			fmt.Fprintln(out, diff)
		} else if len(fields) == 2 && fields[0] == "weekday" {
			y, m, d, ok := parseDate(fields[1])
			if !ok {
				fmt.Fprintln(out, "ERR")
				continue
			}
			// 0001-01-01 is a Monday (proleptic Gregorian).
			days := daysFromCivil(y, m, d)
			wd := ((days % 7) + 7) % 7
			fmt.Fprintln(out, weekdayNames[wd])
		} else {
			fmt.Fprintln(out, "ERR")
		}
	}
}
