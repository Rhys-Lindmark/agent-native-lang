package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strings"
)

func main() {
	readLines(os.Stdin, os.Stdout)
}

func readLines(in io.Reader, out io.Writer) {
	scanner := bufio.NewScanner(in)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		val, err := evalExpr(line)
		if err != nil {
			fmt.Fprintln(out, "ERR", err)
		} else {
			fmt.Fprintln(out, val)
		}
	}
}

type exprError string

func (e exprError) Error() string { return string(e) }

const (
	errParse = exprError("parse")
	errDiv0  = exprError("div0")
)

func evalExpr(s string) (int64, error) {
	p := parser{input: s}
	v, err := p.parseExpr()
	if err != nil {
		return 0, err
	}
	if p.pos < len(p.input) {
		return 0, errParse
	}
	return v, nil
}

type parser struct {
	input string
	pos   int
}

func (p *parser) peek() (byte, bool) {
	if p.pos >= len(p.input) {
		return 0, false
	}
	return p.input[p.pos], true
}

func (p *parser) consume() (byte, bool) {
	c, ok := p.peek()
	if ok {
		p.pos++
	}
	return c, ok
}

func (p *parser) skipSpace() {
	for {
		c, ok := p.peek()
		if !ok || c != ' ' {
			break
		}
		p.pos++
	}
}

func (p *parser) parseExpr() (int64, error) {
	left, err := p.parseTerm()
	if err != nil {
		return 0, err
	}
	for {
		p.skipSpace()
		c, ok := p.peek()
		if !ok || (c != '+' && c != '-') {
			break
		}
		op, _ := p.consume()
		p.skipSpace()
		right, err := p.parseTerm()
		if err != nil {
			return 0, err
		}
		if op == '+' {
			left += right
		} else {
			left -= right
		}
	}
	return left, nil
}

func (p *parser) parseTerm() (int64, error) {
	left, err := p.parseUnary()
	if err != nil {
		return 0, err
	}
	for {
		p.skipSpace()
		c, ok := p.peek()
		if !ok || (c != '*' && c != '/' && c != '%') {
			break
		}
		op, _ := p.consume()
		p.skipSpace()
		right, err := p.parseUnary()
		if err != nil {
			return 0, err
		}
		switch op {
		case '*':
			left *= right
		case '/':
			if right == 0 {
				return 0, errDiv0
			}
			if left < 0 && right < 0 {
				left = -left / -right
			} else if left < 0 {
				left = -((-left) / right)
			} else if right < 0 {
				left = -(left / (-right))
			} else {
				left = left / right
			}
		case '%':
			if right == 0 {
				return 0, errDiv0
			}
			left %= right
		}
	}
	return left, nil
}

func (p *parser) parseUnary() (int64, error) {
	p.skipSpace()
	c, ok := p.peek()
	if ok && c == '-' {
		p.consume()
		v, err := p.parseUnary()
		if err != nil {
			return 0, err
		}
		return -v, nil
	}
	return p.parseAtom()
}

func (p *parser) parseAtom() (int64, error) {
	p.skipSpace()
	c, ok := p.peek()
	if !ok {
		return 0, errParse
	}
	if c == '(' {
		p.consume()
		v, err := p.parseExpr()
		if err != nil {
			return 0, err
		}
		p.skipSpace()
		c2, ok := p.peek()
		if !ok || c2 != ')' {
			return 0, errParse
		}
		p.consume()
		return v, nil
	}
	if c < '0' || c > '9' {
		return 0, errParse
	}
	var num int64
	for {
		d, ok := p.peek()
		if !ok || d < '0' || d > '9' {
			break
		}
		p.consume()
		num = num*10 + int64(d-'0')
	}
	return num, nil
}
