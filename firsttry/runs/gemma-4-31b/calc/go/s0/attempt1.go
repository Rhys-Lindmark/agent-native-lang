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
	typ   int // 0: number, 1: +, 2: -, 3: *, 4: /, 5: %, 6: (, 7: )
	value *big.Int
}

const (
	tNum = iota
	tPlus
	tMinus
	tMul
	tDiv
	tMod
	tLParen
	tRParen
)

type Parser struct {
	tokens []Token
	pos    int
}

func tokenize(s string) ([]Token, error) {
	var tokens []Token
	runes := []rune(s)
	for i := 0; i < len(runes); {
		r := runes[i]
		if unicode.IsSpace(r) {
			i++
			continue
		}
		if unicode.IsDigit(r) {
			start := i
			for i < len(runes) && unicode.IsDigit(runes[i]) {
				i++
			}
			val := new(big.Int)
			val.SetString(string(runes[start:i]), 10)
			tokens = append(tokens, Token{typ: tNum, value: val})
		} else {
			switch r {
			case '+':
				tokens = append(tokens, Token{typ: tPlus})
			case '-':
				tokens = append(tokens, Token{typ: tMinus})
			case '*':
				tokens = append(tokens, Token{typ: tMul})
			case '/':
				tokens = append(tokens, Token{typ: tDiv})
			case '%':
				tokens = append(tokens, Token{typ: tMod})
			case '(':
				tokens = append(tokens, Token{typ: tLParen})
			case ')':
				tokens = append(tokens, Token{typ: tRParen})
			default:
				return nil, fmt.Errorf("ERR parse")
			}
			i++
		}
	}
	return tokens, nil
}

func (p *Parser) peek() Token {
	if p.pos >= len(p.tokens) {
		return Token{typ: -1}
	}
	return p.tokens[p.pos]
}

func (p *Parser) consume() Token {
	t := p.peek()
	p.pos++
	return t
}

func (p *Parser) parseExpr() (*big.Int, error) {
	left, err := p.parseTerm()
	if err != nil {
		return nil, err
	}
	for {
		t := p.peek()
		if t.typ == tPlus || t.typ == tMinus {
			p.consume()
			right, err := p.parseTerm()
			if err != nil {
				return nil, err
			}
			if t.typ == tPlus {
				left.Add(left, right)
			} else {
				left.Sub(left, right)
			}
		} else {
			break
		}
	}
	return left, nil
}

func (p *Parser) parseTerm() (*big.Int, error) {
	left, err := p.parseUnary()
	if err != nil {
		return nil, err
	}
	for {
		t := p.peek()
		if t.typ == tMul || t.typ == tDiv || t.typ == tMod {
			p.consume()
			right, err := p.parseUnary()
			if err != nil {
				return nil, err
			}
			if t.typ == tMul {
				left.Mul(left, right)
			} else {
				if right.Sign() == 0 {
					return nil, fmt.Errorf("ERR div0")
				}
				if t.typ == tDiv {
					left.Quo(left, right) // Quo implements truncation toward zero
				} else {
					left.Rem(left, right) // Rem implements sign of left operand
				}
			}
		} else {
			break
		}
	}
	return left, nil
}

func (p *Parser) parseUnary() (*big.Int, error) {
	if p.peek().typ == tMinus {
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
	t := p.consume()
	if t.typ == tNum {
		return new(big.Int).Set(t.value), nil
	} else if t.typ == tLParen {
		val, err := p.parseExpr()
		if err != nil {
			return nil, err
		}
		if p.consume().typ != tRParen {
			return nil, fmt.Errorf("ERR parse")
		}
		return val, nil
	}
	return nil, fmt.Errorf("ERR parse")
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

		p := &Parser{tokens: tokens}
		result, err := p.parseExpr()
		if err != nil {
			fmt.Println(err.Error())
			continue
		}
		if p.pos != len(tokens) {
			fmt.Println("ERR parse")
			continue
		}
		fmt.Println(result.String())
	}
}
