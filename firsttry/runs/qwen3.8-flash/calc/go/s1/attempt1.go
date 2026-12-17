package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

// Token types
const (
	TOK_INT    = iota
	TOK_PLUS
	TOK_MINUS
	TOK_MUL
	TOK_DIV
	TOK_MOD
	TOK_LPAREN
	TOK_RPAREN
	TOK_EOF
)

type Token struct {
	Type int
	Val  *big.Int // for TOK_INT
}

func tokenize(line string) ([]Token, bool) {
	var tokens []Token
	i := 0
	n := len(line)
	for i < n {
		c := line[i]
		if c == ' ' || c == '\t' {
			i++
			continue
		}
		switch c {
		case '+':
			tokens = append(tokens, Token{Type: TOK_PLUS})
			i++
		case '-':
			tokens = append(tokens, Token{Type: TOK_MINUS})
			i++
		case '*':
			tokens = append(tokens, Token{Type: TOK_MUL})
			i++
		case '/':
			tokens = append(tokens, Token{Type: TOK_DIV})
			i++
		case '%':
			tokens = append(tokens, Token{Type: TOK_MOD})
			i++
		case '(':
			tokens = append(tokens, Token{Type: TOK_LPAREN})
			i++
		case ')':
			tokens = append(tokens, Token{Type: TOK_RPAREN})
			i++
		default:
			if c >= '0' && c <= '9' {
				start := i
				for i < n && line[i] >= '0' && line[i] <= '9' {
					i++
				}
				numStr := line[start:i]
				val := new(big.Int)
				_, ok := val.SetString(numStr, 10)
				if !ok {
					return nil, false
				}
				tokens = append(tokens, Token{Type: TOK_INT, Val: val})
			} else {
				return nil, false
			}
		}
	}
	tokens = append(tokens, Token{Type: TOK_EOF})
	return tokens, true
}

// Parser state
type Parser struct {
	tokens []Token
	pos    int
	err    bool
}

func (p *Parser) peek() Token {
	if p.pos < len(p.tokens) {
		return p.tokens[p.pos]
	}
	return Token{Type: TOK_EOF}
}

func (p *Parser) advance() Token {
	tok := p.peek()
	if p.pos < len(p.tokens) {
		p.pos++
	}
	return tok
}

func (p *Parser) expect(typ int) bool {
	tok := p.advance()
	if tok.Type != typ {
		p.err = true
		return false
	}
	return true
}

// expr   := term (('+' | '-') term)*
func (p *Parser) parseExpr() *big.Int {
	left := p.parseTerm()
	if p.err {
		return nil
	}
	for {
		tok := p.peek()
		if tok.Type == TOK_PLUS || tok.Type == TOK_MINUS {
			p.advance()
			right := p.parseTerm()
			if p.err {
				return nil
			}
			if tok.Type == TOK_PLUS {
				left = new(big.Int).Add(left, right)
			} else {
				left = new(big.Int).Sub(left, right)
			}
		} else {
			break
		}
	}
	return left
}

// term   := unary (('*' | '/' | '%') unary)*
func (p *Parser) parseTerm() *big.Int {
	left := p.parseUnary()
	if p.err {
		return nil
	}
	for {
		tok := p.peek()
		if tok.Type == TOK_MUL || tok.Type == TOK_DIV || tok.Type == TOK_MOD {
			p.advance()
			right := p.parseUnary()
			if p.err {
				return nil
			}
			switch tok.Type {
			case TOK_MUL:
				left = new(big.Int).Mul(left, right)
			case TOK_DIV:
				if right.Sign() == 0 {
					p.err = true
					return nil
				}
				// Truncate toward zero
				q := new(big.Int).Quo(left, right)
				left = q
			case TOK_MOD:
				if right.Sign() == 0 {
					p.err = true
					return nil
				}
				// Remainder with sign of left operand
				r := new(big.Int).Rem(left, right)
				left = r
			}
		} else {
			break
		}
	}
	return left
}

// unary  := '-' unary | atom
func (p *Parser) parseUnary() *big.Int {
	tok := p.peek()
	if tok.Type == TOK_MINUS {
		p.advance()
		val := p.parseUnary()
		if p.err {
			return nil
		}
		return new(big.Int).Neg(val)
	}
	return p.parseAtom()
}

// atom   := non-negative decimal integer | '(' expr ')'
func (p *Parser) parseAtom() *big.Int {
	tok := p.peek()
	if tok.Type == TOK_INT {
		p.advance()
		return new(big.Int).Set(tok.Val)
	}
	if tok.Type == TOK_LPAREN {
		p.advance()
		val := p.parseExpr()
		if p.err {
			return nil
		}
		if !p.expect(TOK_RPAREN) {
			return nil
		}
		return val
	}
	p.err = true
	return nil
}

func evaluateLine(line string) (string, error) {
	line = strings.TrimSpace(line)
	if line == "" {
		return "", nil
	}

	tokens, ok := tokenize(line)
	if !ok {
		return "ERR parse", nil
	}

	p := &Parser{tokens: tokens, pos: 0}
	result := p.parseExpr()
	if p.err {
		return "ERR parse", nil
	}

	// Check if we consumed all tokens (except EOF)
	if p.peek().Type != TOK_EOF {
		return "ERR parse", nil
	}

	if result == nil {
		// This shouldn't happen if no error was set, but just in case
		return "ERR parse", nil
	}

	return result.String(), nil
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		out, _ := evaluateLine(line)
		if out != "" {
			fmt.Println(out)
		}
	}
}
