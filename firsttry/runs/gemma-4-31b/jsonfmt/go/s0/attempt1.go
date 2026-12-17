package main

import (
	"bytes"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"unicode/utf16"
)

type Value struct {
	Kind  int // 0: null, 1: bool, 2: num, 3: str, 4: arr, 5: obj
	Bool  bool
	Num   string
	Str   string
	Arr   []*Value
	Obj   map[string]*Value
}

type Parser struct {
	data []byte
	pos  int
}

func (p *Parser) peek() byte {
	if p.pos >= len(p.data) {
		return 0
	}
	return p.data[p.pos]
}

func (p *Parser) next() byte {
	b := p.peek()
	p.pos++
	return b
}

func (p *Parser) skipWS() {
	for p.pos < len(p.data) {
		b := p.peek()
		if b == ' ' || b == '\t' || b == '\n' || b == '\r' {
			p.pos++
		} else {
			break
		}
	}
}

func (p *Parser) parseValue() (*Value, error) {
	p.skipWS()
	b := p.peek()
	if b == 0 {
		return nil, fmt.Errorf("EOF")
	}
	switch b {
	case '{':
		return p.parseObject()
	case '[':
		return p.parseArray()
	case '"':
		return p.parseString()
	case 't', 'f', 'n':
		return p.parseLiteral()
	case '-', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9':
		return p.parseNumber()
	default:
		return nil, fmt.Errorf("invalid char")
	}
}

func (p *Parser) parseLiteral() (*Value, error) {
	if bytes.HasPrefix(p.data[p.pos:], []byte("true")) {
		p.pos += 4
		return &Value{Kind: 1, Bool: true}, nil
	}
	if bytes.HasPrefix(p.data[p.pos:], []byte("false")) {
		p.pos += 5
		return &Value{Kind: 1, Bool: false}, nil
	}
	if bytes.HasPrefix(p.data[p.pos:], []byte("null")) {
		p.pos += 4
		return &Value{Kind: 0}, nil
	}
	return nil, fmt.Errorf("invalid literal")
}

func (p *Parser) parseNumber() (*Value, error) {
	start := p.pos
	if p.peek() == '-' {
		p.pos++
	}
	if p.pos >= len(p.data) {
		return nil, fmt.Errorf("incomplete number")
	}
	b := p.peek()
	if b == '0' {
		p.pos++
		if p.pos < len(p.data) && (p.data[p.pos] == '0' || (p.data[p.pos] >= '1' && p.data[p.pos] <= '9')) {
			// Check if it's just 0 or starts with 0 followed by digit (invalid)
			// Actually, leading zeros are forbidden unless it's just '0' or '0.'
		}
	} else if b >= '1' && b <= '9' {
		for p.pos < len(p.data) && (p.data[p.pos] >= '0' && p.data[p.pos] <= '9') {
			p.pos++
		}
	} else {
		return nil, fmt.Errorf("invalid digit")
	}

	// Check for leading zero rule: 01 is invalid.
	if start < len(p.data) && p.data[start] != '-' {
		if p.data[start] == '0' && p.pos < len(p.data) && p.data[p.pos] >= '0' && p.data[p.pos] <= '9' {
			// This is a simplified check; the loop above handles digits.
			// If we are here and the first digit was 0 and we found more digits, it's a leading zero.
			// But the loop above only consumes digits. Let's refine.
		}
	}
	// Correcting number logic:
	p.pos = start
	if p.peek() == '-' {
		p.pos++
	}
	if p.pos >= len(p.data) {
		return nil, fmt.Errorf("EOF")
	}
	if p.peek() == '0' {
		p.pos++
		if p.pos < len(p.data) && (p.data[p.pos] >= '0' && p.data[p.pos] <= '9') {
			return nil, fmt.Errorf("leading zero")
		}
	} else if p.peek() >= '1' && p.peek() <= '9' {
		for p.pos < len(p.data) && (p.data[p.pos] >= '0' && p.data[p.pos] <= '9') {
			p.pos++
		}
	} else {
		return nil, fmt.Errorf("invalid number")
	}

	if p.pos < len(p.data) && p.peek() == '.' {
		p.pos++
		if p.pos >= len(p.data) || !(p.data[p.pos] >= '0' && p.data[p.pos] <= '9') {
			return nil, fmt.Errorf("invalid fraction")
		}
		for p.pos < len(p.data) && (p.data[p.pos] >= '0' && p.data[p.pos] <= '9') {
			p.pos++
		}
	}

	if p.pos < len(p.data) && (p.peek() == 'e' || p.peek() == 'E') {
		p.pos++
		if p.pos < len(p.data) && (p.data[p.pos] == '+' || p.data[p.pos] == '-') {
			p.pos++
		}
		if p.pos >= len(p.data) || !(p.data[p.pos] >= '0' && p.data[p.pos] <= '9') {
			return nil, fmt.Errorf("invalid exponent")
		}
		for p.pos < len(p.data) && (p.data[p.pos] >= '0' && p.data[p.pos] <= '9') {
			p.pos++
		}
	}

	return &Value{Kind: 2, Num: string(p.data[start:p.pos])}, nil
}

func (p *Parser) parseString() (*Value, error) {
	p.pos++ // skip "
	var buf []rune
	for {
		if p.pos >= len(p.data) {
			return nil, fmt.Errorf("EOF")
		}
		b := p.next()
		if b == '"' {
			break
		}
		if b == '\\' {
			if p.pos >= len(p.data) {
				return nil, fmt.Errorf("EOF")
			}
			esc := p.next()
			switch esc {
			case '"':
				buf = append(buf, '"')
			case '\\':
				buf = append(buf, '\\')
			case '/':
				buf = append(buf, '/')
			case 'b':
				buf = append(buf, '\b')
			case 'f':
				buf = append(buf, '\f')
			case 'n':
				buf = append(buf, '\n')
			case 'r':
				buf = append(buf, '\r')
			case 't':
				buf = append(buf, '\t')
			case 'u':
				if p.pos+4 > len(p.data) {
					return nil, fmt.Errorf("EOF")
				}
				hex := string(p.data[p.pos : p.pos+4])
				p.pos += 4
				val, err := strconv.ParseUint(hex, 16, 16)
				if err != nil {
					return nil, fmt.Errorf("invalid hex")
				}
				buf = append(buf, rune(val))
			default:
				return nil, fmt.Errorf("invalid escape")
			}
		} else if b < 0x20 {
			return nil, fmt.Errorf("control char")
		} else {
			buf = append(buf, rune(b))
		}
	}
	// Handle surrogate pairs
	var decoded []rune
	for i := 0; i < len(buf); i++ {
		r := buf[i]
		if r >= 0xD800 && r <= 0xDBFF && i+1 < len(buf) && buf[i+1] >= 0xDC00 && buf[i+1] <= 0xDFFF {
			decoded = append(decoded, utf16.Decode([]uint16{uint16(r), uint16(buf[i+1])}[0])) // simplified
			// Wait, utf16.Decode takes a slice.
			pair := utf16.Decode([]uint16{uint16(r), uint16(buf[i+1])})
			decoded = append(decoded, pair...)
			i++
		} else {
			decoded = append(decoded, r)
		}
	}
	// The task asks to decode escapes, then re-encode.
	// We need to store the string in a way that we can re-encode it.
	// Actually, we can just store the decoded runes.
	return &Value{Kind: 3, Str: string(buf)}, nil
}

func (p *Parser) parseArray() (*Value, error) {
	p.pos++ // skip [
	p.skipWS()
	if p.peek() == ']' {
		p.pos++
		return &Value{Kind: 4, Arr: []*Value{}}, nil
	}
	var arr []*Value
	for {
		val, err := p.parseValue()
		if err != nil {
			return nil, err
		}
		arr = append(arr, val)
		p.skipWS()
		b := p.peek()
		if b == ']' {
			p.pos++
			break
		}
		if b != ',' {
			return nil, fmt.Errorf("expected ,")
		}
		p.pos++
		p.skipWS()
		if p.peek() == ']' {
			return nil, fmt.Errorf("trailing comma")
		}
	}
	return &Value{Kind: 4, Arr: arr}, nil
}

func (p *Parser) parseObject() (*Value, error) {
	p.pos++ // skip {
	p.skipWS()
	if p.peek() == '}' {
		p.pos++
		return &Value{Kind: 5, Obj: make(map[string]*Value)}, nil
	}
	obj := make(map[string]*Value)
	for {
		p.skipWS()
		if p.peek() != '"' {
			return nil, fmt.Errorf("expected key")
		}
		keyVal, err := p.parseString()
		if err != nil {
			return nil, err
		}
		key := keyVal.Str
		p.skipWS()
		if p.peek() != ':' {
			return nil, fmt.Errorf("expected :")
		}
		p.pos++
		val, err := p.parseValue()
		if err != nil {
			return nil, err
		}
		obj[key] = val
		p.skipWS()
		b := p.peek()
		if b == '}' {
			p.pos++
			break
		}
		if b != ',' {
			return nil, fmt.Errorf("expected ,")
		}
		p.pos++
		p.skipWS()
		if p.peek() == '}' {
			return nil, fmt.Errorf("trailing comma")
		}
	}
	return &Value{Kind: 5, Obj: obj}, nil
}

func encodeString(s string) string {
	var buf bytes.Buffer
	buf.WriteByte('"')
	for _, r := range s {
		switch r {
		case '"':
			buf.WriteString(`\"`)
		case '\\':
			buf.WriteString(`\\`)
		case '\n':
			buf.WriteString(`\n`)
		case '\t':
			buf.WriteString(`\t`)
		case '\r':
			buf.WriteString(`\r`)
		default:
			if r < 0x20 || (r >= 0xD800 && r <= 0xDFFF) {
				buf.WriteString(fmt.Sprintf(`\u%04x`, r))
			} else {
				buf.WriteRune(r)
			}
		}
	}
	buf.WriteByte('"')
	return buf.String()
}

func printValue(v *Value, indent int) {
	switch v.Kind {
	case 0:
		fmt.Print("null")
	case 1:
		fmt.Print(strconv.FormatBool(v.Bool))
	case 2:
		fmt.Print(v.Num)
	case 3:
		fmt.Print(encodeString(v.Str))
	case 4:
		if len(v.Arr) == 0 {
			fmt.Print("[]")
		} else {
			fmt.Print("[\n")
			for i, item := range v.Arr {
				fmt.Print(fmt.Sprintf("%*s", indent+2, ""))
				printValue(item, indent+2)
				if i < len(v.Arr)-1 {
					fmt.Print(",")
				}
				fmt.Print("\n")
			}
			fmt.Print(fmt.Sprintf("%*s]", indent, ""))
		}
	case 5:
		if len(v.Obj) == 0 {
			fmt.Print("{}")
		} else {
			fmt.Print("{\n")
			keys := make([]string, 0, len(v.Obj))
			for k := range v.Obj {
				keys = append(keys, k)
			}
			sort.Slice(keys, func(i, j int) bool {
				si := []rune(keys[i])
				sj := []rune(keys[j])
				// The task says "UTF-16 code units". In Go, strings are UTF-8.
				// We must convert to UTF-16 to sort correctly.
				u16i := utf16.Encode(si)
				u16j := utf16.Encode(sj)
				for k := 0; k < len(u16i) && k < len(u16j); k++ {
					if u16i[k] != u16j[k] {
						return u16i[k] < u16j[k]
					}
				}
				return len(u16i) < len(u16j)
			})
			for i, k := range keys {
				fmt.Print(fmt.Sprintf("%*s", indent+2, ""))
				fmt.Print(encodeString(k))
				fmt.Print(": ")
				printValue(v.Obj[k], indent+2)
				if i < len(keys)-1 {
					fmt.Print(",")
				}
				fmt.Print("\n")
			}
			fmt.Print(fmt.Sprintf("%*s}", indent, ""))
		}
	}
}

func main() {
	input, err := io.ReadAll(os.Stdin)
	if err != nil {
		fmt.Println("ERR")
		return
	}
	p := &Parser{data: input}
	p.skipWS()
	if p.pos >= len(input) {
		fmt.Println("ERR")
		return
	}
	val, err := p.parseValue()
	if err != nil {
		fmt.Println("ERR")
		return
	}
	p.skipWS()
	if p.pos != len(input) {
		fmt.Println("ERR")
		return
	}
	printValue(val, 0)
	fmt.Println()
}

