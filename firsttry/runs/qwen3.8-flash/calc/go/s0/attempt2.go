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
	TOK_NUM   = iota
	TOK_PLUS
	TOK_MINUS
	TOK_MUL
	TOK_DIV
	TOK_MOD
	TOK_LPAREN
	TOK_RPAREN
	TOK_EOF
	TOK_ERR
)

type Token struct {
	Type  int
	Value *big.Int // only meaningful for TOK_NUM
}

type Lexer struct {
	input string
	pos   int
}

func NewLexer(s string) *Lexer {
	return &Lexer{input: s, pos: 0}
}

func (l *Lexer) skipWhitespace() {
	for l.pos < len(l.input) && l.input[l.pos] == ' ' {
		l.pos++
	}
}

func (l *Lexer) NextToken() Token {
	l.skipWhitespace()
	if l.pos >= len(l.input) {
		return Token{Type: TOK_EOF}
	}

	ch := l.input[l.pos]

	switch ch {
	case '+':
		l.pos++
		return Token{Type: TOK_PLUS}
	case '-':
		l.pos++
		return Token{Type: TOK_MINUS}
	case '*':
		l.pos++
		return Token{Type: TOK_MUL}
	case '/':
		l.pos++
		return Token{Type: TOK_DIV}
	case '%':
		l.pos++
		return Token{Type: TOK_MOD}
	case '(':
		l.pos++
		return Token{Type: TOK_LPAREN}
	case ')':
		l.pos++
		return Token{Type: TOK_RPAREN}
	default:
		if ch >= '0' && ch <= '9' {
			start := l.pos
			for l.pos < len(l.input) && l.input[l.pos] >= '0' && l.input[l.pos] <= '9' {
				l.pos++
			}
			numStr := l.input[start:l.pos]
			val := new(big.Int)
			val.SetString(numStr, 10)
			return Token{Type: TOK_NUM, Value: val}
		}
		// Invalid character
		return Token{Type: TOK_ERR}
	}
}

type Parser struct {
	lexer    *Lexer
	current  Token
	hasError bool
}

func NewParser(lex *Lexer) *Parser {
	p := &Parser{lexer: lex}
	p.advance()
	return p
}

func (p *Parser) advance() {
	if p.hasError {
		return
	}
	tok := p.lexer.NextToken()
	if tok.Type == TOK_ERR {
		p.hasError = true
	}
	p.current = tok
}

func (p *Parser) expect(typ int) bool {
	if p.current.Type == typ {
		p.advance()
		return true
	}
	return false
}

// expr := term (('+' | '-') term)*
func (p *Parser) parseExpr() (*big.Int, error) {
	left, err := p.parseTerm()
	if err != nil {
		return nil, err
	}

	for {
		if p.current.Type == TOK_PLUS {
			p.advance()
			right, err := p.parseTerm()
			if err != nil {
				return nil, err
			}
			left.Add(left, right)
		} else if p.current.Type == TOK_MINUS {
			p.advance()
			right, err := p.parseTerm()
			if err != nil {
				return nil, err
			}
			left.Sub(left, right)
		} else {
			break
		}
	}
	return left, nil
}

// term := unary (('*' | '/' | '%') unary)*
func (p *Parser) parseTerm() (*big.Int, error) {
	left, err := p.parseUnary()
	if err != nil {
		return nil, err
	}

	for {
		if p.current.Type == TOK_MUL {
			p.advance()
			right, err := p.parseUnary()
			if err != nil {
				return nil, err
			}
			left.Mul(left, right)
		} else if p.current.Type == TOK_DIV {
			p.advance()
			right, err := p.parseUnary()
			if err != nil {
				return nil, err
			}
			if right.Sign() == 0 {
				return nil, fmt.Errorf("div0")
			}
			// Integer division truncating toward zero
			left.Div(left, right)
		} else if p.current.Type == TOK_MOD {
			p.advance()
			right, err := p.parseUnary()
			if err != nil {
				return nil, err
			}
			if right.Sign() == 0 {
				return nil, fmt.Errorf("div0")
			}
			// Remainder with sign of left operand
			// Go's big.Int Mod computes a - floor(a/b)*b which is different from C/Java %
			// We need: (a/b)*b + a%b == a where / truncates toward zero
			// So we compute quotient q = a / b (truncating), then r = a - q*b
			q := new(big.Int).Div(left, right) // Div in big.Int truncates toward zero? No, it floors.
			// Actually math/big.Int Div performs Euclidean division (floor).
			// We need truncated division.
			
			// Let's implement truncated division manually or use the property.
			// For integers a and b, truncated division t_div(a,b) = sign(a/b) * abs(a)/abs(b) ? No.
			// Truncated division rounds towards zero.
			// big.Int Div rounds towards negative infinity (floor).
			
			// To get truncated division result:
			// If signs are same, floor == trunc.
			// If signs differ, trunc = floor + 1 (if remainder != 0).
			
			// Alternatively, calculate remainder directly as per definition:
			// a % b = a - (a / b) * b where / is truncated division.
			
			// Let's write a helper for truncated division.
			truncDiv := func(a, b *big.Int) *big.Int {
				// Compute a / b truncating toward zero
				// Use abs values and determine sign
				absA := new(big.Int).Abs(a)
				absB := new(big.Int).Abs(b)
				q := new(big.Int).Div(absA, absB)
				
				// Determine sign of result
				// If a and b have different signs, negate q
				if (a.Sign() < 0 && b.Sign() > 0) || (a.Sign() > 0 && b.Sign() < 0) {
					q.Neg(q)
				}
				return q
			}
			
			q := truncDiv(left, right)
			r := new(big.Int).Mul(q, right)
			left.Sub(left, r)
		} else {
			break
		}
	}
	return left, nil
}

// unary := '-' unary | atom
func (p *Parser) parseUnary() (*big.Int, error) {
	if p.current.Type == TOK_MINUS {
		p.advance()
		val, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		val.Neg(val)
		return val, nil
	}
	return p.parseAtom()
}

// atom := non-negative decimal integer | '(' expr ')'
func (p *Parser) parseAtom() (*big.Int, error) {
	if p.current.Type == TOK_NUM {
		val := new(big.Int).Set(p.current.Value)
		p.advance()
		return val, nil
	}
	if p.current.Type == TOK_LPAREN {
		p.advance()
		val, err := p.parseExpr()
		if err != nil {
			return nil, err
		}
		if !p.expect(TOK_RPAREN) {
			return nil, fmt.Errorf("parse")
		}
		return val, nil
	}
	return nil, fmt.Errorf("parse")
}

func evaluateLine(line string) (string, error) {
	line = strings.TrimSpace(line)
	if line == "" {
		return "", nil // ignore blank lines
	}

	lexer := NewLexer(line)
	parser := NewParser(lexer)

	result, err := parser.parseExpr()
	if err != nil {
		if err.Error() == "div0" {
			return "", fmt.Errorf("ERR div0")
		}
		return "", fmt.Errorf("ERR parse")
	}

	// Check that we consumed the entire input (no trailing tokens except EOF)
	if parser.current.Type != TOK_EOF || parser.hasError {
		return "", fmt.Errorf("ERR parse")
	}

	return result.String(), nil
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	for scanner.Scan() {
		line := scanner.Text()
		out, err := evaluateLine(line)
		if err != nil {
			fmt.Fprintln(writer, err.Error())
		} else if out != "" {
			fmt.Fprintln(writer, out)
		}
		// If out is empty and no error, it was a blank line - skip output
	}
}
