package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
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

func (p *parser) parseExpr() (*big.Int, bool) {
	left, ok := p.parseTerm()
	if !ok {
		return nil, false
	}
	for {
		c := p.peek()
		if c != '+' && c != '-' {
			break
		}
		p.pos++
		right, ok := p.parseTerm()
		if !ok {
			return nil, false
		}
		if c == '+' {
			left = new(big.Int).Add(left, right)
		} else {
			left = new(big.Int).Sub(left, right)
		}
	}
	return left, true
}

func (p *parser) parseTerm() (*big.Int, bool) {
	left, ok := p.parseUnary()
	if !ok {
		return nil, false
	}
	for {
		c := p.peek()
		if c != '*' && c != '/' && c != '%' {
			break
		}
		p.pos++
		right, ok := p.parseUnary()
		if !ok {
			return nil, false
		}
		switch c {
		case '*':
			left = new(big.Int).Mul(left, right)
		case '/':
			if right.Sign() == 0 {
				return nil, false
			}
			left = new(big.Int).Quo(left, right)
		case '%':
			if right.Sign() == 0 {
				return nil, false
			}
			left = new(big.Int).Rem(left, right)
		}
	}
	return left, true
}

func (p *parser) parseUnary() (*big.Int, bool) {
	c := p.peek()
	if c == '-' {
		p.pos++
		v, ok := p.parseUnary()
		if !ok {
			return nil, false
		}
		return new(big.Int).Neg(v), true
	}
	return p.parseAtom()
}

func (p *parser) parseAtom() (*big.Int, bool) {
	c := p.peek()
	if c == '(' {
		p.pos++
		v, ok := p.parseExpr()
		if !ok {
			return nil, false
		}
		if p.peek() != ')' {
			return nil, false
		}
		p.pos++
		return v, true
	}
	if c >= '0' && c <= '9' {
		start := p.pos
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
		v, ok := new(big.Int).SetString(p.s[start:p.pos], 10)
		if !ok {
			return nil, false
		}
		return v, true
	}
	return nil, false
}

func eval(line string) string {
	p := &parser{s: line}
	v, ok := p.parseExpr()
	if !ok {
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
