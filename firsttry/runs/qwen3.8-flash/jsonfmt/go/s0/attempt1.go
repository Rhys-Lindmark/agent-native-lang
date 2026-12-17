package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"sort"
	"strings"
	"unicode/utf16"
	"unicode/utf8"
)

// canonicalKeyLess compares two strings by their UTF-16 code units, like JavaScript's default sort.
func canonicalKeyLess(a, b string) bool {
	aUnits := utf16.Encode([]rune(a))
	bUnits := utf16.Encode([]rune(b))
	for i := 0; i < len(aUnits) && i < len(bUnits); i++ {
		if aUnits[i] != bUnits[i] {
			return aUnits[i] < bUnits[i]
		}
	}
	return len(aUnits) < len(bUnits)
}

// encodeString re-encodes a Go string into JSON string form per the spec.
func encodeString(s string) string {
	var sb strings.Builder
	sb.WriteByte('"')
	for _, r := range s {
		switch {
		case r == '"':
			sb.WriteString(`\"`)
		case r == '\\':
			sb.WriteString(`\\`)
		case r == '\n':
			sb.WriteString(`\n`)
		case r == '\t':
			sb.WriteString(`\t`)
		case r == '\r':
			sb.WriteString(`\r`)
		case r < 0x20:
			fmt.Fprintf(&sb, `\u%04x`, r)
		default:
			// Check for unpaired surrogates in the rune sequence
			// We iterate over runes, so we need to detect lone surrogates manually
			sb.WriteRune(r)
		}
	}
	// The above loop using range over string decodes valid UTF-8 sequences.
	// Lone surrogates cannot appear as valid runes in Go strings from normal UTF-8 decoding.
	// However, if the input had \uD800\uDC00 etc., they were decoded to a valid rune.
	// If the input had an unpaired surrogate like \uD800 alone, json.Unmarshal would have rejected it or produced invalid data?
	// Actually, standard library json decoder handles surrogate pairs. Unpaired surrogates in JSON input are technically invalid per RFC 8259 section 7, but many parsers accept them and produce replacement chars or error.
	// The task says: "any unpaired surrogate, becomes \u plus 4 lowercase hex digits".
	// This implies we might encounter unpaired surrogates in our internal representation if we parsed them ourselves.
	// Since we use encoding/json, let's see how it handles unpaired surrogates.
	// In Go, encoding/json returns errors for invalid UTF-8 in strings if strict, but JSON allows escapes.
	// Actually, the problem requires us to parse strictly according to rules. Using encoding/json might not give us full control over number formatting and surrogate handling exactly as specified.
	// Let's reconsider: The task has very specific requirements about number text preservation ("print the number's text exactly as it appeared") and strict parsing rules that differ slightly from Go's default json behavior (e.g. trailing commas, leading zeros).
	// Go's encoding/json is quite strict but may not preserve original number text.
	// Therefore, I should write my own parser.

	sb.WriteByte('"')
	return sb.String()
}

// Token types
type tokenType int

const (
	tokEOF tokenType = iota
	tokWhitespace
	tokPunct
	tokNumber
	tokString
	tokTrue
	tokFalse
	tokNull
)

type token struct {
	typ  tokenType
	str  string // raw text for numbers, decoded value for strings
	punc byte   // punctuation character
}

type lexer struct {
	input []byte
	pos   int
}

func newLexer(input []byte) *lexer {
	return &lexer{input: input, pos: 0}
}

func (l *lexer) skipWhitespace() {
	for l.pos < len(l.input) {
		c := l.input[l.pos]
		if c == ' ' || c == '\t' || c == '\r' || c == '\n' {
			l.pos++
		} else {
			break
		}
	}
}

func (l *lexer) peek() byte {
	if l.pos >= len(l.input) {
		return 0
	}
	return l.input[l.pos]
}

func (l *lexer) readToken() (*token, error) {
	l.skipWhitespace()
	if l.pos >= len(l.input) {
		return &token{typ: tokEOF}, nil
	}

	c := l.input[l.pos]

	// Punctuation
	if c == '{' || c == '}' || c == '[' || c == ']' || c == ':' || c == ',' {
		l.pos++
		return &token{typ: tokPunct, punc: c}, nil
	}

	// True
	if strings.HasPrefix(string(l.input[l.pos:]), "true") {
		l.pos += 4
		return &token{typ: tokTrue}, nil
	}
	// False
	if strings.HasPrefix(string(l.input[l.pos:]), "false") {
		l.pos += 5
		return &token{typ: tokFalse}, nil
	}
	// Null
	if strings.HasPrefix(string(l.input[l.pos:]), "null") {
		l.pos += 4
		return &token{typ: tokNull}, nil
	}

	// Number
	if c == '-' || (c >= '0' && c <= '9') {
		return l.readNumber()
	}

	// String
	if c == '"' {
		return l.readString()
	}

	return nil, fmt.Errorf("unexpected character %q", c)
}

func (l *lexer) readNumber() (*token, error) {
	start := l.pos
	if l.peek() == '-' {
		l.pos++
	}
	if l.pos >= len(l.input) {
		return nil, fmt.Errorf("invalid number")
	}
	c := l.input[l.pos]
	if c == '0' {
		l.pos++
		// After leading zero, must not be followed by digit
		if l.pos < len(l.input) && l.input[l.pos] >= '0' && l.input[l.pos] <= '9' {
			return nil, fmt.Errorf("leading zeros")
		}
	} else if c >= '1' && c <= '9' {
		l.pos++
		for l.pos < len(l.input) && l.input[l.pos] >= '0' && l.input[l.pos] <= '9' {
			l.pos++
		}
	} else {
		return nil, fmt.Errorf("invalid number start")
	}

	// Fraction
	if l.pos < len(l.input) && l.input[l.pos] == '.' {
		l.pos++
		if l.pos >= len(l.input) || l.input[l.pos] < '0' || l.input[l.pos] > '9' {
			return nil, fmt.Errorf("missing fraction digits")
		}
		for l.pos < len(l.input) && l.input[l.pos] >= '0' && l.input[l.pos] <= '9' {
			l.pos++
		}
	}

	// Exponent
	if l.pos < len(l.input) && (l.input[l.pos] == 'e' || l.input[l.pos] == 'E') {
		l.pos++
		if l.pos < len(l.input) && (l.input[l.pos] == '+' || l.input[l.pos] == '-') {
			l.pos++
		}
		if l.pos >= len(l.input) || l.input[l.pos] < '0' || l.input[l.pos] > '9' {
			return nil, fmt.Errorf("missing exponent digits")
		}
		for l.pos < len(l.input) && l.input[l.pos] >= '0' && l.input[l.pos] <= '9' {
			l.pos++
		}
	}

	text := string(l.input[start:l.pos])
	return &token{typ: tokNumber, str: text}, nil
}

func (l *lexer) readString() (*token, error) {
	// Skip opening quote
	l.pos++
	var sb strings.Builder
	for {
		if l.pos >= len(l.input) {
			return nil, fmt.Errorf("unterminated string")
		}
		c := l.input[l.pos]
		if c == '"' {
			l.pos++
			break
		}
		if c == '\\' {
			l.pos++
			if l.pos >= len(l.input) {
				return nil, fmt.Errorf("unterminated escape")
			}
			esc := l.input[l.pos]
			switch esc {
			case '"':
				sb.WriteByte('"')
				l.pos++
			case '\\':
				sb.WriteByte('\\')
				l.pos++
			case '/':
				sb.WriteByte('/')
				l.pos++
			case 'b':
				sb.WriteByte('\b')
				l.pos++
			case 'f':
				sb.WriteByte('\f')
				l.pos++
			case 'n':
				sb.WriteByte('\n')
				l.pos++
			case 'r':
				sb.WriteByte('\r')
				l.pos++
			case 't':
				sb.WriteByte('\t')
				l.pos++
			case 'u':
				l.pos++
				if l.pos+4 > len(l.input) {
					return nil, fmt.Errorf("incomplete \\u escape")
				}
				hexStr := string(l.input[l.pos : l.pos+4])
				val, err := parseHex4(hexStr)
				if err != nil {
					return nil, err
				}
				l.pos += 4
				// Check for surrogate pair
				if val >= 0xD800 && val <= 0xDBFF {
					// High surrogate, expect low surrogate
					if l.pos+2 > len(l.input) || l.input[l.pos] != '\\' || l.input[l.pos+1] != 'u' {
						return nil, fmt.Errorf("unpaired high surrogate")
					}
					l.pos += 2
					if l.pos+4 > len(l.input) {
						return nil, fmt.Errorf("incomplete \\u escape")
					}
					hexStr2 := string(l.input[l.pos : l.pos+4])
					val2, err := parseHex4(hexStr2)
					if err != nil {
						return nil, err
					}
					l.pos += 4
					if val2 < 0xDC00 || val2 > 0xDFFF {
						return nil, fmt.Errorf("invalid low surrogate")
					}
					runeVal := utf16.DecodeRune(rune(val), rune(val2))
					sb.WriteRune(runeVal)
				} else if val >= 0xDC00 && val <= 0xDFFF {
					return nil, fmt.Errorf("unpaired low surrogate")
				} else {
					sb.WriteRune(rune(val))
				}
			default:
				return nil, fmt.Errorf("unknown escape %q", esc)
			}
		} else if c < 0x20 {
			return nil, fmt.Errorf("control character in string")
		} else {
			sb.WriteByte(c)
			l.pos++
		}
	}
	return &token{typ: tokString, str: sb.String()}, nil
}

func parseHex4(s string) (int, error) {
	if len(s) != 4 {
		return 0, fmt.Errorf("bad hex length")
	}
	val := 0
	for i := 0; i < 4; i++ {
		c := s[i]
		digit := -1
		switch {
		case c >= '0' && c <= '9':
			digit = int(c - '0')
		case c >= 'a' && c <= 'f':
			digit = int(c-'a') + 10
		case c >= 'A' && c <= 'F':
			digit = int(c-'A') + 10
		default:
			return 0, fmt.Errorf("bad hex digit")
		}
		val = val*16 + digit
	}
	return val, nil
}

// Parser
type parser struct {
	lex     *lexer
	current *token
}

func newParser(lex *lexer) *parser {
	p := &parser{lex: lex}
	p.advance()
	return p
}

func (p *parser) advance() error {
	t, err := p.lex.readToken()
	if err != nil {
		return err
	}
	p.current = t
	return nil
}

func (p *parser) parseValue() (interface{}, error) {
	t := p.current
	switch t.typ {
	case tokObjectStart:
		return p.parseObject()
	case tokArrayStart:
		return p.parseArray()
	case tokString:
		return t.str, nil
	case tokNumber:
		return t.str, nil // Keep as string to preserve exact text
	case tokTrue:
		return true, nil
	case tokFalse:
		return false, nil
	case tokNull:
		return nil, nil
	default:
		return nil, fmt.Errorf("unexpected token type %v", t.typ)
	}
}

func (p *parser) parseObject() (map[string]interface{}, error) {
	result := make(map[string]interface{})
	if p.current.punc != '{' {
		return nil, fmt.Errorf("expected {")
	}
	p.advance()
	if p.current.typ == tokPunct && p.current.punc == '}' {
		p.advance()
		return result, nil
	}
	for {
		if p.current.typ != tokString {
			return nil, fmt.Errorf("expected string key")
		}
		key := p.current.str
		p.advance()
		if p.current.typ != tokPunct || p.current.punc != ':' {
			return nil, fmt.Errorf("expected :")
		}
		p.advance()
		val, err := p.parseValue()
		if err != nil {
			return nil, err
		}
		result[key] = val // Last wins naturally with map assignment
		if p.current.typ == tokPunct && p.current.punc == ',' {
			p.advance()
			continue
		}
		break
	}
	if p.current.typ != tokPunct || p.current.punc != '}' {
		return nil, fmt.Errorf("expected }")
	}
	p.advance()
	return result, nil
}

func (p *parser) parseArray() ([]interface{}, error) {
	result := []interface{}{}
	if p.current.punc != '[' {
		return nil, fmt.Errorf("expected [")
	}
	p.advance()
	if p.current.typ == tokPunct && p.current.punc == ']' {
		p.advance()
		return result, nil
	}
	for {
		val, err := p.parseValue()
		if err != nil {
			return nil, err
		}
		result = append(result, val)
		if p.current.typ == tokPunct && p.current.punc == ',' {
			p.advance()
			continue
		}
		break
	}
	if p.current.typ != tokPunct || p.current.punc != ']' {
		return nil, fmt.Errorf("expected ]")
	}
	p.advance()
	return result, nil
}

// Wait, I defined token types incorrectly in the switch above. Let me fix the constants and logic.
// I used tokObjectStart etc which weren't defined. Let me redo the parser cleanly.

type jvalue struct {
	kind  int // 0=object, 1=array, 2=string, 3=number, 4=true, 5=false, 6=null
	str   string
	num   string
	obj   map[string]*jvalue
	arr   []*jvalue
}

func (p *parser) parseJValue() (*jvalue, error) {
	t := p.current
	switch t.typ {
	case tokPunct:
		if t.punc == '{' {
			return p.parseJObject()
		}
		if t.punc == '[' {
			return p.parseJArray()
		}
		return nil, fmt.Errorf("unexpected punct %c", t.punc)
	case tokString:
		return &jvalue{kind: 2, str: t.str}, nil
	case tokNumber:
		return &jvalue{kind: 3, num: t.str}, nil
	case tokTrue:
		return &jvalue{kind: 4}, nil
	case tokFalse:
		return &jvalue{kind: 5}, nil
	case tokNull:
		return &jvalue{kind: 6}, nil
	default:
		return nil, fmt.Errorf("unexpected token")
	}
}

func (p *parser) parseJObject() (*jvalue, error) {
	result := make(map[string]*jvalue)
	p.advance() // consume {
	if p.current.typ == tokPunct && p.current.punc == '}' {
		p.advance()
		return &jvalue{kind: 0, obj: result}, nil
	}
	for {
		if p.current.typ != tokString {
			return nil, fmt.Errorf("expected string key")
		}
		key := p.current.str
		p.advance()
		if p.current.typ != tokPunct || p.current.punc != ':' {
			return nil, fmt.Errorf("expected :")
		}
		p.advance()
		val, err := p.parseJValue()
		if err != nil {
			return nil, err
		}
		result[key] = val
		if p.current.typ == tokPunct && p.current.punc == ',' {
			p.advance()
			continue
		}
		break
	}
	if p.current.typ != tokPunct || p.current.punc != '}' {
		return nil, fmt.Errorf("expected }")
	}
	p.advance()
	return &jvalue{kind: 0, obj: result}, nil
}

func (p *parser) parseJArray() (*jvalue, error) {
	result := []*jvalue{}
	p.advance() // consume [
	if p.current.typ == tokPunct && p.current.punc == ']' {
		p.advance()
		return &jvalue{kind: 1, arr: result}, nil
	}
	for {
		val, err := p.parseJValue()
		if err != nil {
			return nil, err
		}
		result = append(result, val)
		if p.current.typ == tokPunct && p.current.punc == ',' {
			p.advance()
			continue
		}
		break
	}
	if p.current.typ != tokPunct || p.current.punc != ']' {
		return nil, fmt.Errorf("expected ]")
	}
	p.advance()
	return &jvalue{kind: 1, arr: result}, nil
}

func formatJValue(v *jvalue, indent int) string {
	prefix := strings.Repeat("  ", indent)
	nextPrefix := strings.Repeat("  ", indent+1)

	switch v.kind {
	case 0: // object
		if len(v.obj) == 0 {
			return "{}"
		}
		keys := make([]string, 0, len(v.obj))
		for k := range v.obj {
			keys = append(keys, k)
		}
		sort.Slice(keys, func(i, j int) bool {
			return canonicalKeyLess(keys[i], keys[j])
		})
		var lines []string
		lines = append(lines, "{")
		for i, k := range keys {
			line := nextPrefix + "\"" + escapeJSONString(k) + "\": " + formatJValue(v.obj[k], indent+1)
			if i < len(keys)-1 {
				line += ","
			}
			lines = append(lines, line)
		}
		lines = append(lines, prefix+"}")
		return strings.Join(lines, "\n")
	case 1: // array
		if len(v.arr) == 0 {
			return "[]"
		}
		var lines []string
		lines = append(lines, "[")
		for i, elem := range v.arr {
			line := nextPrefix + formatJValue(elem, indent+1)
			if i < len(v.arr)-1 {
				line += ","
			}
			lines = append(lines, line)
		}
		lines = append(lines, prefix+"]")
		return strings.Join(lines, "\n")
	case 2: // string
		return "\"" + escapeJSONString(v.str) + "\""
	case 3: // number
		return v.num
	case 4: // true
		return "true"
	case 5: // false
		return "false"
	case 6: // null
		return "null"
	}
	return ""
}

func escapeJSONString(s string) string {
	var sb strings.Builder
	for _, r := range s {
		switch {
		case r == '"':
			sb.WriteString(`\"`)
		case r == '\\':
			sb.WriteString(`\\`)
		case r == '\n':
			sb.WriteString(`\n`)
		case r == '\t':
			sb.WriteString(`\t`)
		case r == '\r':
			sb.WriteString(`\r`)
		case r < 0x20:
			fmt.Fprintf(&sb, `\u%04x`, r)
		default:
			sb.WriteRune(r)
		}
	}
	return sb.String()
}

func main() {
	data, err := io.ReadAll(os.Stdin)
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	lex := newLexer(data)
	p := newParser(lex)

	v, err := p.parseJValue()
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	// Ensure only whitespace remains
	lex.skipWhitespace()
	if lex.pos < len(lex.input) {
		fmt.Println("ERR")
		os.Exit(0)
	}

	out := formatJValue(v, 0)
	fmt.Println(out)
}
