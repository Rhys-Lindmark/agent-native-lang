package main

import (
	"fmt"
	"io"
	"os"
	"sort"
	"strings"
	"unicode/utf16"
	"unicode/utf8"
)

type parser struct {
	s   string
	pos int
}

func (p *parser) skipWS() {
	for p.pos < len(p.s) {
		c := p.s[p.pos]
		if c == ' ' || c == '\t' || c == '\n' || c == '\r' {
			p.pos++
		} else {
			break
		}
	}
}

func (p *parser) parseValue() (Value, bool) {
	p.skipWS()
	if p.pos >= len(p.s) {
		return Value{}, false
	}
	c := p.s[p.pos]
	switch c {
	case '{':
		return p.parseObject()
	case '[':
		return p.parseArray()
	case '"':
		str, ok := p.parseString()
		if !ok {
			return Value{}, false
		}
		return Value{kind: kindString, str: str}, true
	case 't':
		if strings.HasPrefix(p.s[p.pos:], "true") {
			p.pos += 4
			return Value{kind: kindLiteral, lit: "true"}, true
		}
		return Value{}, false
	case 'f':
		if strings.HasPrefix(p.s[p.pos:], "false") {
			p.pos += 5
			return Value{kind: kindLiteral, lit: "false"}, true
		}
		return Value{}, false
	case 'n':
		if strings.HasPrefix(p.s[p.pos:], "null") {
			p.pos += 4
			return Value{kind: kindLiteral, lit: "null"}, true
		}
		return Value{}, false
	default:
		if c == '-' || (c >= '0' && c <= '9') {
			return p.parseNumber()
		}
		return Value{}, false
	}
}

func (p *parser) parseNumber() (Value, bool) {
	start := p.pos
	if p.pos < len(p.s) && p.s[p.pos] == '-' {
		p.pos++
	}
	// int part
	if p.pos >= len(p.s) {
		return Value{}, false
	}
	if p.s[p.pos] == '0' {
		p.pos++
	} else if p.s[p.pos] >= '1' && p.s[p.pos] <= '9' {
		p.pos++
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	} else {
		return Value{}, false
	}
	// frac
	if p.pos < len(p.s) && p.s[p.pos] == '.' {
		p.pos++
		if p.pos >= len(p.s) || p.s[p.pos] < '0' || p.s[p.pos] > '9' {
			return Value{}, false
		}
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	}
	// exp
	if p.pos < len(p.s) && (p.s[p.pos] == 'e' || p.s[p.pos] == 'E') {
		p.pos++
		if p.pos < len(p.s) && (p.s[p.pos] == '+' || p.s[p.pos] == '-') {
			p.pos++
		}
		if p.pos >= len(p.s) || p.s[p.pos] < '0' || p.s[p.pos] > '9' {
			return Value{}, false
		}
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	}
	return Value{kind: kindNumber, num: p.s[start:p.pos]}, true
}

func (p *parser) parseString() (string, bool) {
	// assumes p.s[p.pos] == '"'
	p.pos++
	var sb strings.Builder
	for {
		if p.pos >= len(p.s) {
			return "", false
		}
		c := p.s[p.pos]
		if c == '"' {
			p.pos++
			return sb.String(), true
		}
		if c == '\\' {
			p.pos++
			if p.pos >= len(p.s) {
				return "", false
			}
			e := p.s[p.pos]
			switch e {
			case '"':
				sb.WriteByte('"')
				p.pos++
			case '\\':
				sb.WriteByte('\\')
				p.pos++
			case '/':
				sb.WriteByte('/')
				p.pos++
			case 'b':
				sb.WriteByte('\b')
				p.pos++
			case 'f':
				sb.WriteByte('\f')
				p.pos++
			case 'n':
				sb.WriteByte('\n')
				p.pos++
			case 'r':
				sb.WriteByte('\r')
				p.pos++
			case 't':
				sb.WriteByte('\t')
				p.pos++
			case 'u':
				p.pos++
				r, ok := p.parseHex4()
				if !ok {
					return "", false
				}
				if utf16.IsSurrogate(rune(r)) {
					if r >= 0xD800 && r <= 0xDBFF {
						// high surrogate, try to read low
						if p.pos+1 < len(p.s) && p.s[p.pos] == '\\' && p.s[p.pos+1] == 'u' {
							save := p.pos
							p.pos += 2
							r2, ok2 := p.parseHex4()
							if ok2 && r2 >= 0xDC00 && r2 <= 0xDFFF {
								combined := utf16.DecodeRune(rune(r), rune(r2))
								sb.WriteRune(combined)
								continue
							}
							p.pos = save
						}
						// unpaired high surrogate -> will be encoded later as \uXXXX
						sb.WriteRune(rune(r))
					} else {
						// unpaired low surrogate
						sb.WriteRune(rune(r))
					}
				} else {
					sb.WriteRune(rune(r))
				}
			default:
				return "", false
			}
		} else if c < 0x20 {
			return "", false
		} else if c < 0x80 {
			sb.WriteByte(c)
			p.pos++
		} else {
			r, size := utf8.DecodeRuneInString(p.s[p.pos:])
			if r == utf8.RuneError && size == 1 {
				return "", false
			}
			sb.WriteRune(r)
			p.pos += size
		}
	}
}

func (p *parser) parseHex4() (int, bool) {
	if p.pos+4 > len(p.s) {
		return 0, false
	}
	v := 0
	for i := 0; i < 4; i++ {
		c := p.s[p.pos+i]
		var d int
		switch {
		case c >= '0' && c <= '9':
			d = int(c - '0')
		case c >= 'a' && c <= 'f':
			d = int(c-'a') + 10
		case c >= 'A' && c <= 'F':
			d = int(c-'A') + 10
		default:
			return 0, false
		}
		v = v*16 + d
	}
	p.pos += 4
	return v, true
}

func (p *parser) parseArray() (Value, bool) {
	p.pos++ // '['
	p.skipWS()
	if p.pos < len(p.s) && p.s[p.pos] == ']' {
		p.pos++
		return Value{kind: kindArray, arr: []Value{}}, true
	}
	var arr []Value
	for {
		p.skipWS()
		v, ok := p.parseValue()
		if !ok {
			return Value{}, false
		}
		arr = append(arr, v)
		p.skipWS()
		if p.pos >= len(p.s) {
			return Value{}, false
		}
		if p.s[p.pos] == ',' {
			p.pos++
			continue
		}
		if p.s[p.pos] == ']' {
			p.pos++
			break
		}
		return Value{}, false
	}
	return Value{kind: kindArray, arr: arr}, true
}

func (p *parser) parseObject() (Value, bool) {
	p.pos++ // '{'
	p.skipWS()
	obj := map[string]Value{}
	if p.pos < len(p.s) && p.s[p.pos] == '}' {
		p.pos++
		return Value{kind: kindObject, obj: obj}, true
	}
	for {
		p.skipWS()
		if p.pos >= len(p.s) || p.s[p.pos] != '"' {
			return Value{}, false
		}
		key, ok := p.parseString()
		if !ok {
			return Value{}, false
		}
		p.skipWS()
		if p.pos >= len(p.s) || p.s[p.pos] != ':' {
			return Value{}, false
		}
		p.pos++
		p.skipWS()
		val, ok := p.parseValue()
		if !ok {
			return Value{}, false
		}
		obj[key] = val
		p.skipWS()
		if p.pos >= len(p.s) {
			return Value{}, false
		}
		if p.s[p.pos] == ',' {
			p.pos++
			continue
		}
		if p.s[p.pos] == '}' {
			p.pos++
			break
		}
		return Value{}, false
	}
	return Value{kind: kindObject, obj: obj}, true
}

type kind int

const (
	kindString kind = iota
	kindNumber
	kindLiteral
	kindArray
	kindObject
)

type Value struct {
	kind kind
	str  string
	num  string
	lit  string
	arr  []Value
	obj  map[string]Value
}

func encodeString(sb *strings.Builder, s string) {
	sb.WriteByte('"')
	for _, r := range s {
		switch r {
		case '"':
			sb.WriteString("\\\"")
		case '\\':
			sb.WriteString("\\\\")
		case '\n':
			sb.WriteString("\\n")
		case '\t':
			sb.WriteString("\\t")
		case '\r':
			sb.WriteString("\\r")
		default:
			if r < 0x20 || (r >= 0xD800 && r <= 0xDFFF) {
				fmt.Fprintf(sb, "\\u%04x", r)
			} else {
				sb.WriteRune(r)
			}
		}
	}
	sb.WriteByte('"')
}

func utf16Less(a, b string) bool {
	ua := utf16.Encode([]rune(a))
	ub := utf16.Encode([]rune(b))
	n := len(ua)
	if len(ub) < n {
		n = len(ub)
	}
	for i := 0; i < n; i++ {
		if ua[i] != ub[i] {
			return ua[i] < ub[i]
		}
	}
	return len(ua) < len(ub)
}

func output(sb *strings.Builder, v Value, indent int) {
	switch v.kind {
	case kindString:
		encodeString(sb, v.str)
	case kindNumber:
		sb.WriteString(v.num)
	case kindLiteral:
		sb.WriteString(v.lit)
	case kindArray:
		if len(v.arr) == 0 {
			sb.WriteString("[]")
			return
		}
		sb.WriteString("[\n")
		for i, e := range v.arr {
			for j := 0; j < indent+2; j++ {
				sb.WriteByte(' ')
			}
			output(sb, e, indent+2)
			if i < len(v.arr)-1 {
				sb.WriteByte(',')
			}
			sb.WriteByte('\n')
		}
		for j := 0; j < indent; j++ {
			sb.WriteByte(' ')
		}
		sb.WriteByte(']')
	case kindObject:
		if len(v.obj) == 0 {
			sb.WriteString("{}")
			return
		}
		keys := make([]string, 0, len(v.obj))
		for k := range v.obj {
			keys = append(keys, k)
		}
		sort.Slice(keys, func(i, j int) bool {
			return utf16Less(keys[i], keys[j])
		})
		sb.WriteString("{\n")
		for i, k := range keys {
			for j := 0; j < indent+2; j++ {
				sb.WriteByte(' ')
			}
			encodeString(sb, k)
			sb.WriteString(": ")
			output(sb, v.obj[k], indent+2)
			if i < len(keys)-1 {
				sb.WriteByte(',')
			}
			sb.WriteByte('\n')
		}
		for j := 0; j < indent; j++ {
			sb.WriteByte(' ')
		}
		sb.WriteByte('}')
	}
}

func main() {
	data, err := io.ReadAll(os.Stdin)
	if err != nil {
		fmt.Println("ERR")
		return
	}
	p := &parser{s: string(data)}
	v, ok := p.parseValue()
	if !ok {
		fmt.Println("ERR")
		return
	}
	p.skipWS()
	if p.pos != len(p.s) {
		fmt.Println("ERR")
		return
	}
	var sb strings.Builder
	output(&sb, v, 0)
	sb.WriteByte('\n')
	os.Stdout.WriteString(sb.String())
}
