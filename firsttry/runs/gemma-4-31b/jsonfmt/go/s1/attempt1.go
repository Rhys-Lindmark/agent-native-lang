package main

import (
	"bufio"
	"bytes"
	"fmt"
	"io"
	"os"
	"sort"
	"strconv"
	"unicode/utf16"
)

type Value struct {
	typ   int // 0: null, 1: bool, 2: number, 3: string, 4: array, 5: object
	boolV bool
	numV  string
	strV  string
	arrV  []Value
	objV  map[string]Value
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

func (p *Parser) skipWhitespace() {
	for p.pos < len(p.data) {
		b := p.peek()
		if b == ' ' || b == '\t' || b == '\n' || b == '\r' {
			p.next()
		} else {
			break
		}
	}
}

func (p *Parser) parseValue() (Value, error) {
	p.skipWhitespace()
	b := p.peek()
	if b == 0 {
		return Value{}, fmt.Errorf("EOF")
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
		return Value{}, fmt.Errorf("invalid char")
	}
}

func (p *Parser) parseLiteral() (Value, error) {
	if bytes.HasPrefix(p.data[p.pos:], []byte("true")) {
		p.pos += 4
		return Value{typ: 1, boolV: true}, nil
	}
	if bytes.HasPrefix(p.data[p.pos:], []byte("false")) {
		p.pos += 5
		return Value{typ: 1, boolV: false}, nil
	}
	if bytes.HasPrefix(p.data[p.pos:], []byte("null")) {
		p.pos += 4
		return Value{typ: 0}, nil
	}
	return Value{}, fmt.Errorf("invalid literal")
}

func (p *Parser) parseNumber() (Value, error) {
	start := p.pos
	if p.peek() == '-' {
		p.next()
	} else if p.peek() == '0' {
		p.next()
		if p.peek() >= '0' && p.peek() <= '9' {
			return Value{}, fmt.Errorf("leading zero")
		}
	} else if p.peek() >= '1' && p.peek() <= '9' {
		for p.peek() >= '0' && p.peek() <= '9' {
			p.next()
		}
	} else {
		return Value{}, fmt.Errorf("invalid digit")
	}

	if p.peek() == '.' {
		p.next()
		if p.peek() < '0' || p.peek() > '9' {
			return Value{}, fmt.Errorf("missing decimal digit")
		}
		for p.peek() >= '0' && p.peek() <= '9' {
			p.next()
		}
	}

	if p.peek() == 'e' || p.peek() == 'E' {
		p.next()
		if p.peek() == '+' || p.peek() == '-' {
			p.next()
		}
		if p.peek() < '0' || p.peek() > '9' {
			return Value{}, fmt.Errorf("missing exponent digit")
		}
		for p.peek() >= '0' && p.peek() <= '9' {
			p.next()
		}
	}

	end := p.pos
	numStr := string(p.data[start:end])
	// Validate with strconv to ensure it's a valid float
	if _, err := strconv.ParseFloat(numStr, 64); err != nil {
		return Value{}, err
	}
	return Value{typ: 2, numV: numStr}, nil
}

func (p *Parser) parseString() (Value, error) {
	p.next() // skip opening "
	var buf bytes.Buffer
	for {
		b := p.next()
		if b == 0 {
			return Value{}, fmt.Errorf("unclosed string")
		}
		if b == '"' {
			break
		}
		if b == '\\' {
			esc := p.next()
			if esc == 0 {
				return Value{}, fmt.Errorf("trailing backslash")
			}
			switch esc {
			case '"':
				buf.WriteByte('"')
			case '\\':
				buf.WriteByte('\\')
			case '/':
				buf.WriteByte('/')
			case 'b':
				buf.WriteByte('\b')
			case 'f':
				buf.WriteByte('\f')
			case 'n':
				buf.WriteByte('\n')
			case 'r':
				buf.WriteByte('\r')
			case 't':
				buf.WriteByte('\t')
			case 'u':
				var hex [4]byte
				for i := 0; i < 4; i++ {
					hex[i] = p.next()
					if hex[i] == 0 {
						return Value{}, fmt.Errorf("truncated unicode")
					}
				}
				val, err := strconv.ParseUint(string(hex[:]), 16, 16)
				if err != nil {
					return Value{}, err
				}
				buf.WriteByte(byte(val >> 8))
				buf.WriteByte(byte(val))
			default:
				return Value{}, fmt.Errorf("invalid escape")
			}
		} else if b < 0x20 {
			return Value{}, fmt.Errorf("control char in string")
		} else {
			buf.WriteByte(b)
		}
	}

	// Fix UTF-16 surrogate pairs in the decoded string
	raw := buf.Bytes()
	var decoded bytes.Buffer
	for i := 0; i < len(raw); i++ {
		r := raw[i]
		if i+1 < len(raw) && r >= 0xD8 && r <= 0xDB && raw[i+1] >= 0xDC && raw[i+1] <= 0xDF {
			u16_1 := uint16(r)
			u16_2 := uint16(raw[i+1])
			cp := (uint32(u16_1&0x3FF) << 10) | uint32(u16_2&0x3FF)
			cp += 0x10000
			decoded.WriteRune(rune(cp))
			i++
		} else {
			decoded.WriteByte(r)
		}
	}

	return Value{typ: 3, strV: decoded.String()}, nil
}

func (p *Parser) parseArray() (Value, error) {
	p.next() // [
	p.skipWhitespace()
	if p.peek() == ']' {
		p.next()
		return Value{typ: 4, arrV: []Value{}}, nil
	}

	var arr []Value
	for {
		val, err := p.parseValue()
		if err != nil {
			return Value{}, err
		}
		arr = append(arr, val)
		p.skipWhitespace()
		b := p.next()
		if b == ']' {
			break
		}
		if b != ',' {
			return Value{}, fmt.Errorf("expected , or ]")
		}
		p.skipWhitespace()
		if p.peek() == ']' {
			return Value{}, fmt.Errorf("trailing comma")
		}
	}
	return Value{typ: 4, arrV: arr}, nil
}

func (p *Parser) parseObject() (Value, error) {
	p.next() // {
	p.skipWhitespace()
	if p.peek() == '}' {
		p.next()
		return Value{typ: 5, objV: make(map[string]Value)}, nil
	}

	obj := make(map[string]Value)
	for {
		p.skipWhitespace()
		if p.peek() != '"' {
			return Value{}, fmt.Errorf("expected string key")
		}
		keyVal, err := p.parseString()
		if err != nil {
			return Value{}, err
		}
		key := keyVal.strV

		p.skipWhitespace()
		if p.next() != ':' {
			return Value{}, fmt.Errorf("expected :")
		}

		val, err := p.parseValue()
		if err != nil {
			return Value{}, err
		}
		obj[key] = val

		p.skipWhitespace()
		b := p.next()
		if b == '}' {
			break
		}
		if b != ',' {
			return Value{}, fmt.Errorf("expected , or }")
		}
		p.skipWhitespace()
		if p.peek() == '}' {
			return Value{}, fmt.Errorf("trailing comma")
		}
	}
	return Value{typ: 5, objV: obj}, nil
}

func printValue(v Value, indent int, isLast bool) {
	prefix := ""
	for i := 0; i < indent; i++ {
		prefix += "  "
	}

	switch v.typ {
	case 0:
		fmt.Print("null")
	case 1:
		if v.boolV {
			fmt.Print("true")
		} else {
			fmt.Print("false")
		}
	case 2:
		fmt.Print(v.numV)
	case 3:
		fmt.Print("\"")
		for _, r := range v.strV {
			switch r {
			case '"':
				fmt.Print(`\"`)
			case '\\':
				fmt.Print(`\\`)
			case '\n':
				fmt.Print(`\n`)
			case '\t':
				fmt.Print(`\t`)
			case '\r':
				fmt.Print(`\r`)
			default:
				if r < 0x20 || (r >= 0xD800 && r <= 0xDFFF) {
					fmt.Printf(`\u%04x`, r)
				} else {
					fmt.Print(string(r))
				}
			}
		}
		fmt.Print("\"")
	case 4:
		if len(v.arrV) == 0 {
			fmt.Print("[]")
		} else {
			fmt.Print("[\n")
			for i, item := range v.arrV {
				fmt.Print(prefix + "  ")
				printValue(item, indent+1, i == len(v.arrV)-1)
				if i < len(v.arrV)-1 {
					fmt.Print(",")
				}
				fmt.Print("\n")
			}
			fmt.Print(prefix + "]")
		}
	case 5:
		if len(v.objV) == 0 {
			fmt.Print("{}")
		} else {
			fmt.Print("{\n")
			keys := make([]string, 0, len(v.objV))
			for k := range v.objV {
				keys = append(keys, k)
			}
			sort.Slice(keys, func(i, j int) bool {
				return compareUTF16(keys[i], keys[j])
			})
			for i, k := range keys {
				fmt.Printf("%s  \"%s\": ", prefix, k)
				printValue(v.objV[k], indent+1, false)
				if i < len(keys)-1 {
					fmt.Print(",")
				}
				fmt.Print("\n")
			}
			fmt.Print(prefix + "}")
		}
	}
}

func compareUTF16(a, b string) bool {
	ra := []uint16{}
	for _, r := range a {
		if r > 0xFFFF {
			r1, r2 := utf16.EncodeRune(r)
			ra = append(ra, r1, r2)
		} else {
			ra = append(ra, uint16(r))
		}
	}
	rb := []uint16{}
	for _, r := range b {
		if r > 0xFFFF {
			r1, r2 := utf16.EncodeRune(r)
			rb = append(rb, r1, r2)
		} else {
			rb = append(rb, uint16(r))
		}
	}
	for i := 0; i < len(ra) && i < len(rb); i++ {
		if ra[i] != rb[i] {
			return ra[i] < rb[i]
		}
	}
	return len(ra) < len(rb)
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var buf bytes.Buffer
	_, err := io.Copy(&buf, reader)
	if err != nil {
		fmt.Print("ERR\n")
		return
	}
	data := buf.Bytes()
	p := &Parser{data: data, pos: 0}
	p.skipWhitespace()
	if p.pos >= len(data) {
		fmt.Print("ERR\n")
		return
	}
	val, err := p.parseValue()
	if err != nil {
		fmt.Print("ERR\n")
		return
	}
	p.skipWhitespace()
	if p.pos != len(data) {
		fmt.Print("ERR\n")
		return
	}
	printValue(val, 0, true)
	fmt.Print("\n")
}

