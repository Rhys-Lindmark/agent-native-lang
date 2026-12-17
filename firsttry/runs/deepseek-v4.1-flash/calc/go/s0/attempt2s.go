package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

type node struct {
	kind byte // 'n' number, '+', '-', '*', '/', '%', 'u' unary minus
	val  *big.Int
	l, r *node
}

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
		left = &node{kind: c, l: left, r: right}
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
		left = &node{kind: c, l: left, r: right}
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
		return &node{kind: 'u', l: v}, true
	}
	return p.parseAtom()
}

func (p *parser) parseAtom() (*node, bool) {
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
		return &node{kind: 'n', val: v}, true
	}
	return nil, false
}

var errDiv0 = fmt.Errorf("div0")

func evalNode(n *node) (*big.Int, error) {
	switch n.kind {
	case 'n':
		return n.val, nil
	case 'u':
		v, err := evalNode(n.l)
		if err != nil {
			return nil, err
		}
		return new(big.Int).Neg(v), nil
	case '+':
		l, err := evalNode(n.l)
		if err != nil {
			return nil, err
		}
		r, err := evalNode(n.r)
		if err != nil {
			return nil, err
		}
		return new(big.Int).Add(l, r), nil
	case '-':
		l, err := evalNode(n.l)
		if err != nil {
			return nil, err
		}
		r, err := evalNode(n.r)
		if err != nil {
			return nil, err
		}
		return new(big.Int).Sub(l, r), nil
	case '*':
		l, err := evalNode(n.l)
		if err != nil {
			return nil, err
		}
		r, err := evalNode(n.r)
		if err != nil {
			return nil, err
		}
		return new(big.Int).Mul(l, r), nil
	case '/':
		l, err := evalNode(n.l)
		if err != nil {
			return nil, err
		}
		r, err := evalNode(n.r)
		if err != nil {
			return nil, err
		}
		if r.Sign() == 0 {
			return nil, errDiv0
		}
		return new(big.Int).Quo(l, r), nil
	case '%':
		l, err := evalNode(n.l)
		if err != nil {
			return nil, err
		}
		r, err := evalNode(n.r)
		if err != nil {
			return nil, err
		}
		if r.Sign() == 0 {
			return nil, errDiv0
		}
		return new(big.Int).Rem(l, r), nil
	}
	return nil, fmt.Errorf("bad node")
}

func eval(line string) string {
	p := &parser{s: line}
	root, ok := p.parseExpr()
	if !ok {
		return "ERR parse"
	}
	p.skip()
	if p.pos != len(p.s) {
		return "ERR parse"
	}
	v, err := evalNode(root)
	if err != nil {
		return "ERR div0"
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
