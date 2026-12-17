package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strings"
	"unicode/utf16"
	"unicode/utf8"
)

type Kind int

const (
	KNull Kind = iota
	KBool
	KNum
	KStr
	KArr
	KObj
)

type Value struct {
	kind  Kind
	b     bool
	num   string
	str   string   // decoded string (may contain unpaired surrogates as runes? we'll store as []rune to preserve unpaired)
	runes []rune
	arr   []*Value
	obj   []Member
}

type Member struct {
	key   []rune
	value *Value
}

type parser struct {
	s   []byte
	pos int
}

func (p *parser) skipWS() {
	for p.pos < len(p.s) {
		c := p.s[p.pos]
		if c == ' ' || c == '\t' || c == '\r' || c == '\n' {
			p.pos++
		} else {
			break
		}
	}
}

func (p *parser) eof() bool { return p.pos >= len(p.s) }

func (p *parser) parseValue() (*Value, bool) {
	p.skipWS()
	if p.eof() {
		return nil, false
	}
	c := p.s[p.pos]
	switch {
	case c == '{':
		return p.parseObject()
	case c == '[':
		return p.parseArray()
	case c == '"':
		r, ok := p.parseString()
		if !ok {
			return nil, false
		}
		return &Value{kind: KStr, runes: r}, true
	case c == 't':
		if p.match("true") {
			return &Value{kind: KBool, b: true}, true
		}
		return nil, false
	case c == 'f':
		if p.match("false") {
			return &Value{kind: KBool, b: false}, true
		}
		return nil, false
	case c == 'n':
		if p.match("null") {
			return &Value{kind: KNull}, true
		}
		return nil, false
	case c == '-' || (c >= '0' && c <= '9'):
		return p.parseNumber()
	}
	return nil, false
}

func (p *parser) match(s string) bool {
	if p.pos+len(s) > len(p.s) {
		return false
	}
	if string(p.s[p.pos:p.pos+len(s)]) != s {
		return false
	}
	p.pos += len(s)
	return true
}

func (p *parser) parseNumber() (*Value, bool) {
	start := p.pos
	if p.pos < len(p.s) && p.s[p.pos] == '-' {
		p.pos++
	}
	if p.eof() {
		return nil, false
	}
	c := p.s[p.pos]
	if c == '0' {
		p.pos++
	} else if c >= '1' && c <= '9' {
		p.pos++
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	} else {
		return nil, false
	}
	if p.pos < len(p.s) && p.s[p.pos] == '.' {
		p.pos++
		if p.eof() || p.s[p.pos] < '0' || p.s[p.pos] > '9' {
			return nil, false
		}
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	}
	if p.pos < len(p.s) && (p.s[p.pos] == 'e' || p.s[p.pos] == 'E') {
		p.pos++
		if p.pos < len(p.s) && (p.s[p.pos] == '+' || p.s[p.pos] == '-') {
			p.pos++
		}
		if p.eof() || p.s[p.pos] < '0' || p.s[p.pos] > '9' {
			return nil, false
		}
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	}
	return &Value{kind: KNum, num: string(p.s[start:p.pos])}, true
}

func hexVal(c byte) (int, bool) {
	switch {
	case c >= '0' && c <= '9':
		return int(c - '0'), true
	case c >= 'a' && c <= 'f':
		return int(c-'a') + 10, true
	case c >= 'A' && c <= 'F':
		return int(c-'A') + 10, true
	}
	return 0, false
}

func (p *parser) parseHex4() (rune, bool) {
	if p.pos+4 > len(p.s) {
		return 0, false
	}
	var v rune
	for i := 0; i < 4; i++ {
		h, ok := hexVal(p.s[p.pos+i])
		if !ok {
			return 0, false
		}
		v = v*16 + rune(h)
	}
	p.pos += 4
	return v, true
}

func (p *parser) parseString() ([]rune, bool) {
	if p.eof() || p.s[p.pos] != '"' {
		return nil, false
	}
	p.pos++
	var out []rune
	for {
		if p.eof() {
			return nil, false
		}
		c := p.s[p.pos]
		if c == '"' {
			p.pos++
			return out, true
		}
		if c < 0x20 {
			return nil, false
		}
		if c == '\\' {
			p.pos++
			if p.eof() {
				return nil, false
			}
			e := p.s[p.pos]
			p.pos++
			switch e {
			case '"':
				out = append(out, '"')
			case '\\':
				out = append(out, '\\')
			case '/':
				out = append(out, '/')
			case 'b':
				out = append(out, '\b')
			case 'f':
				out = append(out, '\f')
			case 'n':
				out = append(out, '\n')
			case 'r':
				out = append(out, '\r')
			case 't':
				out = append(out, '\t')
			case 'u':
				r, ok := p.parseHex4()
				if !ok {
					return nil, false
				}
				if r >= 0xD800 && r <= 0xDBFF {
					// high surrogate, look for low
					if p.pos+1 < len(p.s) && p.s[p.pos] == '\\' && p.s[p.pos+1] == 'u' {
						save := p.pos
						p.pos += 2
						r2, ok := p.parseHex4()
						if !ok {
							return nil, false
						}
						if r2 >= 0xDC00 && r2 <= 0xDFFF {
							combined := utf16.DecodeRune(r, r2)
							out = append(out, combined)
						} else {
							// unpaired high, emit as-is
							out = append(out, r)
							p.pos = save
						}
					} else {
						out = append(out, r)
					}
				} else if r >= 0xDC00 && r <= 0xDFFF {
					out = append(out, r)
				} else {
					out = append(out, r)
				}
			default:
				return nil, false
			}
		} else {
			// decode UTF-8
			r, size := utf8.DecodeRune(p.s[p.pos:])
			if r == utf8.RuneError && size == 1 {
				return nil, false
			}
			out = append(out, r)
			p.pos += size
		}
	}
}

func (p *parser) parseArray() (*Value, bool) {
	p.pos++ // [
	p.skipWS()
	if !p.eof() && p.s[p.pos] == ']' {
		p.pos++
		return &Value{kind: KArr, arr: []*Value{}}, true
	}
	v := &Value{kind: KArr}
	for {
		elem, ok := p.parseValue()
		if !ok {
			return nil, false
		}
		v.arr = append(v.arr, elem)
		p.skipWS()
		if p.eof() {
			return nil, false
		}
		c := p.s[p.pos]
		if c == ',' {
			p.pos++
			continue
		}
		if c == ']' {
			p.pos++
			return v, true
		}
		return nil, false
	}
}

func (p *parser) parseObject() (*Value, bool) {
	p.pos++ // {
	p.skipWS()
	if !p.eof() && p.s[p.pos] == '}' {
		p.pos++
		return &Value{kind: KObj, obj: []Member{}}, true
	}
	v := &Value{kind: KObj}
	for {
		p.skipWS()
		if p.eof() || p.s[p.pos] != '"' {
			return nil, false
		}
		key, ok := p.parseString()
		if !ok {
			return nil, false
		}
		p.skipWS()
		if p.eof() || p.s[p.pos] != ':' {
			return nil, false
		}
		p.pos++
		val, ok := p.parseValue()
		if !ok {
			return nil, false
		}
		v.obj = append(v.obj, Member{key: key, value: val})
		p.skipWS()
		if p.eof() {
			return nil, false
		}
		c := p.s[p.pos]
		if c == ',' {
			p.pos++
			continue
		}
		if c == '}' {
			p.pos++
			return v, true
		}
		return nil, false
	}
}

// Compare two []rune by UTF-16 code units
func compareUTF16(a, b []rune) int {
	ua := utf16.Encode(a)
	ub := utf16.Encode(b)
	n := len(ua)
	if len(ub) < n {
		n = len(ub)
	}
	for i := 0; i < n; i++ {
		if ua[i] != ub[i] {
			if ua[i] < ub[i] {
				return -1
			}
			return 1
		}
	}
	if len(ua) < len(ub) {
		return -1
	}
	if len(ua) > len(ub) {
		return 1
	}
	return 0
}

func writeString(sb *strings.Builder, runes []rune) {
	sb.WriteByte('"')
	for _, r := range runes {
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

func writeValue(sb *strings.Builder, v *Value, indent int) {
	switch v.kind {
	case KNull:
		sb.WriteString("null")
	case KBool:
		if v.b {
			sb.WriteString("true")
		} else {
			sb.WriteString("false")
		}
	case KNum:
		sb.WriteString(v.num)
	case KStr:
		writeString(sb, v.runes)
	case KArr:
		if len(v.arr) == 0 {
			sb.WriteString("[]")
			return
		}
		sb.WriteString("[\n")
		for i, e := range v.arr {
			sb.WriteString(strings.Repeat("  ", indent+1))
			writeValue(sb, e, indent+1)
			if i < len(v.arr)-1 {
				sb.WriteByte(',')
			}
			sb.WriteByte('\n')
		}
		sb.WriteString(strings.Repeat("  ", indent))
		sb.WriteByte(']')
	case KObj:
		if len(v.obj) == 0 {
			sb.WriteString("{}")
			return
		}
		members := make([]Member, len(v.obj))
		copy(members, v.obj)
		sort.SliceStable(members, func(i, j int) bool {
			return compareUTF16(members[i].key, members[j].key) < 0
		})
		sb.WriteString("{\n")
		for i, m := range members {
			sb.WriteString(strings.Repeat("  ", indent+1))
			writeString(sb, m.key)
			sb.WriteString(": ")
			writeValue(sb, m.value, indent+1)
			if i < len(members)-1 {
				sb.WriteByte(',')
			}
			sb.WriteByte('\n')
		}
		sb.WriteString(strings.Repeat("  ", indent))
		sb.WriteByte('}')
	}
}

func main() {
	data, err := readAll(os.Stdin)
	if err != nil {
		fmt.Println("ERR")
		return
	}
	p := &parser{s: data}
	v, ok := p.parseValue()
	if !ok {
		fmt.Println("ERR")
		return
	}
	p.skipWS()
	if !p.eof() {
		fmt.Println("ERR")
		return
	}
	var sb strings.Builder
	writeValue(&sb, v, 0)
	sb.WriteByte('\n')
	os.Stdout.WriteString(sb.String())
}

func readAll(f *os.File) ([]byte, error) {
	r := bufio.NewReader(f)
	var buf []byte
	tmp := make([]byte, 4096)
	for {
		n, err := r.Read(tmp)
		if n > 0 {
			buf = append(buf, tmp[:n]...)
		}
		if err != nil {
			if err.Error() == "EOF" {
				return buf, nil
			}
			return buf, nil
		}
	}
}
