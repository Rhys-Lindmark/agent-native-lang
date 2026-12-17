package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
	"unicode"
)

type Token struct {
	typ   int
	value string
}

const (
	TINT = iota
	TPLUS
	TMINUS
	TSTAR
	TSLASH
	TMOD
	TLPAREN
	TRPAREN
	TEOF
)

type Parser struct {
	tokens []Token
	pos    int
}

func tokenize(s string) ([]Token, error) {
	var tokens []Token
	i := 0
	for i < len(s) {
		c := rune(s[i])
		if unicode.IsSpace(c) {
			i++
			continue
		}
		switch c {
		case '+':
			tokens = append(tokens, Token{TPLUS, "+"})
			i++
		case '-':
			tokens = append(tokens, Token{TMINUS, "-"})
			i++
		case '*':
			tokens = append(tokens, Token{TSTAR, "*"})
			i++
		case '/':
			tokens = append(tokens, Token{TSLASH, "/"})
			i++
		case '%':
			tokens = append(tokens, Token{TMOD, "%"})
			i++
		case '(':
			tokens = append(tokens, Token{TLPAREN, "("})
			i++
		case ')':
			tokens = append(tokens, Token{TRPAREN, ")"})
			i++
		default:
			if unicode.IsDigit(c) {
				start := i
				for i < len(s) && unicode.IsDigit(rune(s[i])) {
					i++
				}
				tokens = append(tokens, Token{TINT, s[start:i]})
			} else {
				return nil, fmt.Errorf("invalid char")
			}
		}
	}
	tokens = append(tokens, Token{TEOF, ""})
	return tokens, nil
}

func (p *Parser) peek() Token {
	return p.tokens[p.pos]
}

func (p *Parser) consume() Token {
	t := p.peek()
	if t.typ != TEOF {
		p.pos++
	}
	return t
}

func (p *Parser) parseExpr() (*big.Int, error) {
	val, err := p.parseTerm()
	if err != nil {
		return nil, err
	}

	for {
		tok := p.peek()
		if tok.typ == TPLUS {
			p.consume()
			rhs, err := p.parseTerm()
			if err != nil {
				return nil, err
			}
			val = new(big.Int).Add(val, rhs)
		} else if tok.typ == TMINUS {
			p.consume()
			rhs, err := p.parseTerm()
			if err != nil {
				return nil, err
			}
			val = new(big.Int).Sub(val, rhs)
		} else {
			break
		}
	}
	return val, nil
}

func (p *Parser) parseTerm() (*big.Int, error) {
	val, err := p.parseUnary()
	if err != nil {
		return nil, err
	}

	for {
		tok := p.peek()
		if tok.typ == TSTAR {
			p.consume()
			rhs, err := p.parseUnary()
			if err != nil {
				return nil, err
			}
			val = new(big.Int).Mul(val, rhs)
		} else if tok.typ == TSLASH {
			p.consume()
			rhs, err := p.parseUnary()
			if err != nil {
				return nil, err
			}
			if rhs.Sign() == 0 {
				return nil, fmt.Errorf("div0")
			}
			val = new(big.Int).Quo(val, rhs) // Quo implements truncate towards zero
		} else if tok.typ == TMOD {
			p.consume()
			rhs, err := p.parseUnary()
			if err != nil {
				return nil, err
			}
			if rhs.Sign() == 0 {
				return nil, fmt.Errorf("div0")
			}
			val = new(big.Int).Rem(val, rhs) // Rem implements remainder with sign of dividend
		} else {
			break
		}
	}
	return val, nil
}

func (p *Parser) parseUnary() (*big.Int, error) {
	if p.peek().typ == TMINUS {
		p.consume()
		val, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		return new(big.Int).Neg(val), nil
	}
	return p.parseAtom()
}

func (p *Parser) parseAtom() (*big.Int, error) {
	tok := p.consume()
	if tok.typ == TINT {
		n := new(big.Int)
		n, ok := n.SetString(tok.value, 10)
		if !ok {
			return nil, fmt.Errorf("parse")
		}
		return n, nil
	} else if tok.typ == TLPAREN {
		val, err := p.parseExpr()
		if err != nil {
			return nil, err
		}
		if p.consume().typ != TRPAREN {
			return nil, fmt.Errorf("parse")
		}
		return val, nil
	}
	return nil, fmt.Errorf("parse")
}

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

		p := &Parser{tokens: tokens, pos: 0}
		result, err := p.parseExpr()

		if err != nil {
			if err.Error() == "div0" {
				fmt.Println("ERR div0")
			} else {
				fmt.Println("ERR parse")
			}
		} else if p.peek().typ != TEOF {
			fmt.Println("ERR parse")
		} else {
			fmt.Println(result.String())
		}
	}
}
