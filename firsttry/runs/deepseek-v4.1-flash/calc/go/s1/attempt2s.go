package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

type node interface{}

type numNode struct{ v *big.Int }
type binNode struct {
	op    byte
	left  node
	right node
}
type negNode struct{ x node }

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

func (p *parser) parseExpr() (node, bool) {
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
		left = &binNode{op: c, left: left, right: right}
	}
	return left, true
}

func (p *parser) parseTerm() (node, bool) {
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
		left = &binNode{op: c, left: left, right: right}
	}
	return left, true
}

func (p *parser) parseUnary() (node, bool) {
	c := p.peek()
	if c == '-' {
		p.pos++
		x, ok := p.parseUnary()
		if !ok {
			return nil, false
		}
		return &negNode{x: x}, true
	}
	return p.parseAtom()
}

func (p *parser) parseAtom() (node, bool) {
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
		return &numNode{v: v}, true
	}
	if c == '(' {
		p.pos++
		x, ok := p.parseExpr()
		if !ok {
			return nil, false
		}
		if p.peek() != ')' {
			return nil, false
		}
		p.pos++
		return x, true
	}
	return nil, false
}

var errDiv0 = fmt.Errorf("div0")

func eval(n node) (*big.Int, error) {
	switch t := n.(type) {
	case *numNode:
		return new(big.Int).Set(t.v), nil
	case *negNode:
		v, err := eval(t.x)
		if err != nil {
			return nil, err
		}
		return new(big.Int).Neg(v), nil
	case *binNode:
		l, err := eval(t.left)
		if err != nil {
			return nil, err
		}
		r, err := eval(t.right)
		if err != nil {
			return nil, err
		}
		switch t.op {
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
	return nil, fmt.Errorf("bad")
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
		tree, ok := p.parseExpr()
		if !ok {
			fmt.Fprintln(out, "ERR parse")
			continue
		}
		p.skipSpaces()
		if p.pos != len(line) {
			fmt.Fprintln(out, "ERR parse")
			continue
		}
		v, err := eval(tree)
		if err != nil {
			fmt.Fprintln(out, "ERR div0")
			continue
		}
		fmt.Fprintln(out, v.String())
	}
}
