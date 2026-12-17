package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

type nodeKind int

const (
	nNum nodeKind = iota
	nNeg
	nBin
)

type node struct {
	kind nodeKind
	val  *big.Int // for nNum
	op   byte     // for nBin
	l, r *node
}

type parser struct {
	s   string
	pos int
}

func (p *parser) skipSpaces() {
	for p.pos < len(p.s) && p.s[p.pos] == ' ' {
		p.pos++
	}
}

func (p *parser) peek() byte {
	p.skipSpaces()
	if p.pos >= len(p.s) {
		return 0
	}
	return p.s[p.pos]
}

func (p *parser) parseExpr() (*node, bool) {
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
		left = &node{kind: nBin, op: c, l: left, r: right}
	}
	return left, true
}

func (p *parser) parseTerm() (*node, bool) {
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
		left = &node{kind: nBin, op: c, l: left, r: right}
	}
	return left, true
}

func (p *parser) parseUnary() (*node, bool) {
	c := p.peek()
	if c == '-' {
		p.pos++
		v, ok := p.parseUnary()
		if !ok {
			return nil, false
		}
		return &node{kind: nNeg, l: v}, true
	}
	return p.parseAtom()
}

func (p *parser) parseAtom() (*node, bool) {
	c := p.peek()
	if c >= '0' && c <= '9' {
		start := p.pos
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
		v, ok := new(big.Int).SetString(p.s[start:p.pos], 10)
		if !ok {
			return nil, false
		}
		return &node{kind: nNum, val: v}, true
	}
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
	return nil, false
}

var errDiv0 = fmt.Errorf("div0")

func eval(n *node) (*big.Int, error) {
	switch n.kind {
	case nNum:
		return n.val, nil
	case nNeg:
		v, err := eval(n.l)
		if err != nil {
			return nil, err
		}
		return new(big.Int).Neg(v), nil
	case nBin:
		l, err := eval(n.l)
		if err != nil {
			return nil, err
		}
		r, err := eval(n.r)
		if err != nil {
			return nil, err
		}
		switch n.op {
		case '+':
			return new(big.Int).Add(l, r), nil
		case '-':
			return new(big.Int).Sub(l, r), nil
		case '*':
			return new(big.Int).Mul(l, r), nil
		case '/':
			if r.Sign() == 0 {
				return nil, errDiv0
			}
			return new(big.Int).Quo(l, r), nil
		case '%':
			if r.Sign() == 0 {
				return nil, errDiv0
			}
			return new(big.Int).Rem(l, r), nil
		}
	}
	return nil, errDiv0
}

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
		p := &parser{s: line}
		root, ok := p.parseExpr()
		if !ok {
			fmt.Fprintln(out, "ERR parse")
			continue
		}
		p.skipSpaces()
		if p.pos != len(line) {
			fmt.Fprintln(out, "ERR parse")
			continue
		}
		v, err := eval(root)
		if err != nil {
			fmt.Fprintln(out, "ERR div0")
			continue
		}
		fmt.Fprintln(out, v.String())
	}
}
