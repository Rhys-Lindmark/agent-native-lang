package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func isLeap(y int) bool {
	return (y%4 == 0 && y%100 != 0) || y%400 == 0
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

func daysFromCivil(y, m, d int) int {
	yy := y
	if m <= 2 {
		yy--
	}
	era := yy / 400
	if yy < 0 && yy%400 != 0 {
		era--
	}
	yoe := yy - era*400
	var mp int
	if m > 2 {
		mp = m - 3
	} else {
		mp = m + 9
	}
	doy := (153*mp+2)/5 + d - 1
	doe := yoe*365 + yoe/4 - yoe/100 + doy
	return era*146097 + doe
}

func civilFromDays(z int) (int, int, int) {
	era := z / 146097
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

func inRange(y, m, d int) bool {
	if y < 1 || y > 9999 {
		return false
	}
	if m < 1 || m > 12 {
		return false
	}
	if d < 1 || d > daysInMonth(y, m) {
		return false
	}
	return true
}

var weekdayNames = []string{"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		if strings.TrimSpace(line) == "" {
			continue
		}
		tokens := strings.Split(line, " ")
		ok := true
		for _, t := range tokens {
			if t == "" {
				ok = false
				break
			}
		}
		if !ok {
			fmt.Fprintln(out, "ERR")
			continue
		}
		result, valid := process(tokens)
		if !valid {
			fmt.Fprintln(out, "ERR")
		} else {
			fmt.Fprintln(out, result)
		}
	}
}

func process(tokens []string) (string, bool) {
	if len(tokens) == 0 {
		return "", false
	}
	switch tokens[0] {
	case "weekday":
		if len(tokens) != 2 {
			return "", false
		}
		y, m, d, ok := parseDate(tokens[1])
		if !ok {
			return "", false
		}
		// 0001-01-01 is Monday.
		base := daysFromCivil(1, 1, 1)
		diff := daysFromCivil(y, m, d) - base
		wd := diff % 7
		if wd < 0 {
			wd += 7
		}
		return weekdayNames[wd], true
	default:
		if len(tokens) != 3 {
			return "", false
		}
		y1, m1, d1, ok := parseDate(tokens[0])
		if !ok {
			return "", false
		}
		op := tokens[1]
		if op == "+" {
			n, err := strconv.Atoi(tokens[2])
			if err != nil {
				return "", false
			}
			base := daysFromCivil(y1, m1, d1)
			target := base + n
			minDays := daysFromCivil(1, 1, 1)
			maxDays := daysFromCivil(9999, 12, 31)
			if target < minDays || target > maxDays {
				return "", false
			}
			y, m, d := civilFromDays(target)
			if !inRange(y, m, d) {
				return "", false
			}
			return formatDate(y, m, d), true
		} else if op == "-" {
			y2, m2, d2, ok2 := parseDate(tokens[2])
			if !ok2 {
				return "", false
			}
			diff := daysFromCivil(y1, m1, d1) - daysFromCivil(y2, m2, d2)
			return strconv.Itoa(diff), true
		}
		return "", false
	}
}
