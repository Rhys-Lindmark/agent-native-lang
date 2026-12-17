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
	err    error // nil if no error, otherwise "parse" or "div0"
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
		if p.err == nil {
			p.err = fmt.Errorf("parse")
		}
		return false
	}
	return true
}

// expr   := term (('+' | '-') term)*
func (p *Parser) parseExpr() *big.Int {
	left := p.parseTerm()
	if p.err != nil {
		return nil
	}
	for {
		tok := p.peek()
		if tok.Type == TOK_PLUS || tok.Type == TOK_MINUS {
			p.advance()
			right := p.parseTerm()
			if p.err != nil {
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
	if p.err != nil {
		return nil
	}
	for {
		tok := p.peek()
		if tok.Type == TOK_MUL || tok.Type == TOK_DIV || tok.Type == TOK_MOD {
			p.advance()
			right := p.parseUnary()
			if p.err != nil {
				return nil
			}
			switch tok.Type {
			case TOK_MUL:
				left = new(big.Int).Mul(left, right)
			case TOK_DIV:
				if right.Sign() == 0 {
					if p.err == nil {
						p.err = fmt.Errorf("div0")
					}
					return nil
				}
				// Truncate toward zero
				q := new(big.Int).Quo(left, right)
				left = q
			case TOK_MOD:
				if right.Sign() == 0 {
					if p.err == nil {
						p.err = fmt.Errorf("div0")
					}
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
		if p.err != nil {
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
		if p.err != nil {
			return nil
		}
		if !p.expect(TOK_RPAREN) {
			return nil
		}
		return val
	}
	if p.err == nil {
		p.err = fmt.Errorf("parse")
	}
	return nil
}

func evaluateLine(line string) string {
	line = strings.TrimSpace(line)
	if line == "" {
		return ""
	}

	tokens, ok := tokenize(line)
	if !ok {
		return "ERR parse"
	}

	p := &Parser{tokens: tokens, pos: 0}
	result := p.parseExpr()
	
	// If there was an error during parsing/evaluation, report it.
	// Note: The problem states "Check the whole line's syntax before evaluating anything".
	// However, standard recursive descent parsers evaluate as they go. 
	// The key constraint is that `1/0+` should be `ERR parse`.
	// In my current implementation, `1/0` sets div0 error immediately when encountering `/0`.
	// Then `+` is parsed, but since err is already set, we might stop early?
	// Let's trace `1/0+`:
	// parseExpr -> parseTerm -> parseUnary(1) -> peek('/') -> advance -> parseUnary(0) -> returns 0.
	// In parseTerm loop: sees DIV, advances, calls parseUnary which returns 0.
	// Checks right.Sign()==0 -> sets p.err = div0. Returns nil.
	// Back in parseExpr: left is nil? No, parseTerm returned nil because of error.
	// parseExpr checks p.err != nil, returns nil.
	// Main code: result is nil. But we haven't checked if there are remaining tokens!
	// The input `1/0+` has token `+` after `0`.
	// My parser stops at the first error. It does NOT check if the rest of the string is valid syntax.
	// The requirement says: "Check the whole line's syntax before evaluating anything".
	// This implies we should ideally do a full syntax check first, or ensure that even if an evaluation error occurs, 
	// we don't miss a subsequent syntax error.
	// Actually, usually "syntax check before evaluation" means if there is ANY syntax error anywhere, print ERR parse.
	// If the syntax is perfect, then check for division by zero.
	// So `1/0+` has a trailing `+` which makes it syntactically invalid (expression ends with operator).
	// Therefore it must be `ERR parse`.
	// `1/0` is syntactically valid, so it evaluates and hits div0 -> `ERR div0`.
	
	// To fix this, I need to separate syntax checking from evaluation, OR continue parsing to detect syntax errors even if an eval error occurred?
	// Simpler approach: Do a pure syntax pass first? Or modify the parser to not stop on div0 until the end?
	// If I change the parser to record div0 but continue parsing, then at the end:
	// 1. If any syntax error occurred -> ERR parse
	// 2. Else if any div0 occurred -> ERR div0
	// 3. Else output result
	
	// Let's refactor slightly. Instead of stopping immediately on div0, we can note it and continue parsing structure.
	// However, returning nil values complicates arithmetic.
	// Alternative: Two-pass. First pass validates grammar strictly without computing values. Second pass computes.
	// Given the constraints, a single pass where we prioritize syntax errors over runtime errors is needed.
	// If I encounter a div0, I shouldn't return immediately if there are more tokens to check for syntax validity.
	
	// Let's try modifying the parser to allow "soft" errors for div0 but hard errors for syntax.
	// Actually, the easiest way is to check if the entire input is consumed successfully.
	// If p.err is "parse", return "ERR parse".
	// If p.err is "div0", we still need to know if the rest of the line was syntactically correct.
	
	// Revised strategy:
	// The parser functions return (value, error). 
	// If a syntax error is found, we abort.
	// If a div0 is found, we mark it but continue parsing the structure to ensure no later syntax errors exist.
	// Wait, if I continue parsing after div0, what value do I use? I can use 0 or keep the previous value, it doesn't matter for the final result if we're going to print ERR anyway, BUT we must distinguish between "Syntax Error somewhere" vs "Div0 only".
	// If there is a Syntax Error AFTER a Div0, it should be ERR parse.
	// Example: `1/0 + )` -> Div0 at /0, Syntax Error at ). Result should be ERR parse.
	// Example: `1/0 + 1` -> Div0 at /0, Syntax OK. Result should be ERR div0.
	
	// So, I will change the error handling.
	// `p.err` will track the "highest priority" error. Parse > Div0.
	// Or simply: run the parser. If it finishes consuming all tokens, check flags.
	// If it fails to consume all tokens due to unexpected token, it's Parse error.
	// If it encounters div0, it sets a flag but continues trying to parse?
	// Continuing to parse after div0 is tricky because we don't have a valid number to operate on.
	// We can substitute a dummy value (e.g., 0) for the operand that caused div0? No, div0 happens when divisor is 0.
	// If divisor is 0, we can't compute quotient. But we can skip the operation and assume the result is 0 (dummy) to continue parsing the rest of the expression structure.
	
	// Let's implement this:
	// - Maintain a boolean `hasDiv0`.
	// - When dividing/modding by zero, set `hasDiv0 = true`, and return a dummy value (e.g., big.NewInt(0)) to allow parsing to continue.
	// - If a syntax error occurs, return immediately with `errParse`.
	// - At the end, if `errParse` occurred, print `ERR parse`.
	// - Else if `hasDiv0` occurred, print `ERR div0`.
	// - Else print result.

	// Re-implementing parser logic with this strategy.
	
	// Reset parser for new strategy
	p = &Parser{tokens: tokens, pos: 0, hasDiv0: false, parseErr: false}
	result := p.parseExpr()
	
	if p.parseErr {
		return "ERR parse"
	}
	if p.hasDiv0 {
		return "ERR div0"
	}
	if result == nil {
		return "ERR parse" // Should not happen if no errors
	}
	
	// Check if all tokens consumed
	if p.peek().Type != TOK_EOF {
		return "ERR parse"
	}
	
	return result.String()
}

// Updated Parser Struct
type Parser2 struct {
	tokens  []Token
	pos     int
	hasDiv0 bool
	parseErr bool
}

func (p *Parser2) peek() Token {
	if p.pos < len(p.tokens) {
		return p.tokens[p.pos]
	}
	return Token{Type: TOK_EOF}
}

func (p *Parser2) advance() Token {
	tok := p.peek()
	if p.pos < len(p.tokens) {
		p.pos++
	}
	return tok
}

func (p *Parser2) expect(typ int) bool {
	tok := p.advance()
	if tok.Type != typ {
		p.parseErr = true
		return false
	}
	return true
}

func (p *Parser2) parseExpr() *big.Int {
	left := p.parseTerm()
	if p.parseErr {
		return nil
	}
	for {
		tok := p.peek()
		if tok.Type == TOK_PLUS || tok.Type == TOK_MINUS {
			p.advance()
			right := p.parseTerm()
			if p.parseErr {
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

func (p *Parser2) parseTerm() *big.Int {
	left := p.parseUnary()
	if p.parseErr {
		return nil
	}
	for {
		tok := p.peek()
		if tok.Type == TOK_MUL || tok.Type == TOK_DIV || tok.Type == TOK_MOD {
			p.advance()
			right := p.parseUnary()
			if p.parseErr {
				return nil
			}
			switch tok.Type {
			case TOK_MUL:
				left = new(big.Int).Mul(left, right)
			case TOK_DIV:
				if right.Sign() == 0 {
					p.hasDiv0 = true
					left = big.NewInt(0) // Dummy value to continue parsing
				} else {
					left = new(big.Int).Quo(left, right)
				}
			case TOK_MOD:
				if right.Sign() == 0 {
					p.hasDiv0 = true
					left = big.NewInt(0) // Dummy value to continue parsing
				} else {
					left = new(big.Int).Rem(left, right)
				}
			}
		} else {
			break
		}
	}
	return left
}

func (p *Parser2) parseUnary() *big.Int {
	tok := p.peek()
	if tok.Type == TOK_MINUS {
		p.advance()
		val := p.parseUnary()
		if p.parseErr {
			return nil
		}
		return new(big.Int).Neg(val)
	}
	return p.parseAtom()
}

func (p *Parser2) parseAtom() *big.Int {
	tok := p.peek()
	if tok.Type == TOK_INT {
		p.advance()
		return new(big.Int).Set(tok.Val)
	}
	if tok.Type == TOK_LPAREN {
		p.advance()
		val := p.parseExpr()
		if p.parseErr {
			return nil
		}
		if !p.expect(TOK_RPAREN) {
			return nil
		}
		return val
	}
	p.parseErr = true
	return nil
}

func evaluateLineFixed(line string) string {
	line = strings.TrimSpace(line)
	if line == "" {
		return ""
	}

	tokens, ok := tokenize(line)
	if !ok {
		return "ERR parse"
	}

	p := &Parser2{tokens: tokens, pos: 0}
	result := p.parseExpr()
	
	if p.parseErr {
		return "ERR parse"
	}
	
	// Check if we consumed all tokens
	if p.peek().Type != TOK_EOF {
		return "ERR parse"
	}
	
	if p.hasDiv0 {
		return "ERR div0"
	}
	
	if result == nil {
		return "ERR parse"
	}
	
	return result.String()
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	for scanner.Scan() {
		line := scanner.Text()
		out := evaluateLineFixed(line)
		if out != "" {
			fmt.Println(out)
		}
	}
}
