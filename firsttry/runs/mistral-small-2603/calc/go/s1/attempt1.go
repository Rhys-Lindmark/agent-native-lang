package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		tokens, err := tokenize(line)
		if err != nil {
			fmt.Println("ERR parse")
			continue
		}
		val, err := parseExpr(tokens)
		if err != nil {
			fmt.Println("ERR parse")
			continue
		}
		if len(tokens) > 0 {
			fmt.Println("ERR parse")
			continue
		}
		fmt.Println(val)
	}
	if err := scanner.Err(); err != nil {
		os.Exit(1)
	}
}

func tokenize(line string) ([]string, error) {
	var tokens []string
	i := 0
	for i < len(line) {
		c := line[i]
		switch {
		case c == ' ':
			i++
		case c == '+' || c == '-' || c == '*' || c == '/' || c == '%' || c == '(' || c == ')':
			tokens = append(tokens, string(c))
			i++
		case '0' <= c && c <= '9':
			j := i
			for j < len(line) && '0' <= line[j] && line[j] <= '9' {
				j++
			}
			tokens = append(tokens, line[i:j])
			i = j
		default:
			return nil, fmt.Errorf("invalid character %c", c)
		}
	}
	return tokens, nil
}

func parseExpr(tokens []string) (int, error) {
	val, tokens, err := parseTerm(tokens)
	if err != nil {
		return 0, err
	}
	for len(tokens) > 0 && (tokens[0] == "+" || tokens[0] == "-") {
		op := tokens[0]
		tokens = tokens[1:]
		right, t, err := parseTerm(tokens)
		if err != nil {
			return 0, err
		}
		tokens = t
		if op == "+" {
			val += right
		} else {
			val -= right
		}
	}
	return val, nil
}

func parseTerm(tokens []string) (int, []string, error) {
	val, tokens, err := parseUnary(tokens)
	if err != nil {
		return 0, nil, err
	}
	for len(tokens) > 0 && (tokens[0] == "*" || tokens[0] == "/" || tokens[0] == "%") {
		op := tokens[0]
		tokens = tokens[1:]
		right, t, err := parseUnary(tokens)
		if err != nil {
			return 0, nil, err
		}
		tokens = t
		switch op {
		case "*":
			val *= right
		case "/":
			if right == 0 {
				return 0, nil, fmt.Errorf("div0")
			}
			if val < 0 && right < 0 {
				val = -val / -right
			} else if val < 0 {
				val = -((-val) / right)
			} else if right < 0 {
				val = -(val / (-right))
			} else {
				val /= right
			}
		case "%":
			if right == 0 {
				return 0, nil, fmt.Errorf("div0")
			}
			if val < 0 {
				val = -((-val) % right)
			} else {
				val %= right
			}
		}
	}
	return val, tokens, nil
}

func parseUnary(tokens []string) (int, []string, error) {
	if len(tokens) > 0 && tokens[0] == "-" {
		tokens = tokens[1:]
		val, t, err := parseUnary(tokens)
		if err != nil {
			return 0, nil, err
		}
		return -val, t, nil
	}
	return parseAtom(tokens)
}

func parseAtom(tokens []string) (int, []string, error) {
	if len(tokens) == 0 {
		return 0, nil, fmt.Errorf("unexpected end")
	}
	switch tokens[0] {
	case "(":
		tokens = tokens[1:]
		val, t, err := parseExpr(tokens)
		if err != nil {
			return 0, nil, err
		}
		if len(t) == 0 || t[0] != ")" {
			return 0, nil, fmt.Errorf("unexpected token")
		}
		return val, t[1:], nil
	default:
		if len(tokens) == 0 || tokens[0][0] < '0' || tokens[0][0] > '9' {
			return 0, nil, fmt.Errorf("expected number or (")
		}
		n, err := strconv.Atoi(tokens[0])
		if err != nil {
			return 0, nil, fmt.Errorf("bad number")
		}
		return n, tokens[1:], nil
	}
}
