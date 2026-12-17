package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

type errKind int

const (
	errNone errKind = iota
	errParse
	errDiv0
)

type parser struct {
	s   string
	pos int
}

func (p *parser) skip() {
	for p.pos < len(p.s) && (p.s[p.pos] == ' ' || p.s[p.pos] == '\t') {
		p.pos++
	}
}

func (p *parser) peek() byte {
	p.skip()
	if p.pos < len(p.s) {
		return p.s[p.pos]
	}
	return 0
}

func (p *parser) parseExpr() (*big.Int, errKind) {
	left, err := p.parseTerm()
	if err != errNone {
		return nil, err
	}
	for {
		c := p.peek()
		if c != '+' && c != '-' {
			break
		}
		p.pos++
		right, err := p.parseTerm()
		if err != errNone {
			return nil, err
		}
		if c == '+' {
			left = new(big.Int).Add(left, right)
		} else {
			left = new(big.Int).Sub(left, right)
		}
	}
	return left, errNone
}

func (p *parser) parseTerm() (*big.Int, errKind) {
	left, err := p.parseUnary()
	if err != errNone {
		return nil, err
	}
	for {
		c := p.peek()
		if c != '*' && c != '/' && c != '%' {
			break
		}
		p.pos++
		right, err := p.parseUnary()
		if err != errNone {
			return nil, err
		}
		switch c {
		case '*':
			left = new(big.Int).Mul(left, right)
		case '/':
			if right.Sign() == 0 {
				return nil, errDiv0
			}
			left = new(big.Int).Quo(left, right)
		case '%':
			if right.Sign() == 0 {
				return nil, errDiv0
			}
			left = new(big.Int).Rem(left, right)
		}
	}
	return left, errNone
}

func (p *parser) parseUnary() (*big.Int, errKind) {
	c := p.peek()
	if c == '-' {
		p.pos++
		v, err := p.parseUnary()
		if err != errNone {
			return nil, err
		}
		return new(big.Int).Neg(v), errNone
	}
	return p.parseAtom()
}

func (p *parser) parseAtom() (*big.Int, errKind) {
	c := p.peek()
	if c == '(' {
		p.pos++
		v, err := p.parseExpr()
		if err != errNone {
			return nil, err
		}
		if p.peek() != ')' {
			return nil, errParse
		}
		p.pos++
		return v, errNone
	}
	if c >= '0' && c <= '9' {
		start := p.pos
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
		v, ok := new(big.Int).SetString(p.s[start:p.pos], 10)
		if !ok {
			return nil, errParse
		}
		return v, errNone
	}
	return nil, errParse
}

func eval(line string) string {
	p := &parser{s: line}
	v, err := p.parseExpr()
	if err != errNone {
		if err == errDiv0 {
			return "ERR div0"
		}
		return "ERR parse"
	}
	p.skip()
	if p.pos != len(p.s) {
		return "ERR parse"
	}
	return v.String()
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for scanner.Scan() {
		line := strings.TrimRight(scanner.Text(), "\r")
		if strings.TrimSpace(line) == "" {
			continue
		}
		fmt.Fprintln(out, eval(line))
	}
}
