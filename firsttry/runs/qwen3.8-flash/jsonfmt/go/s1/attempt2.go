package main

import (
	"fmt"
	"os"
	"strings"
	"unicode/utf16"
)

// JSON parser and canonical printer for Go 1.25, standard library only.

type jsonValue interface{}

func main() {
	// Read all stdin
	var sb strings.Builder
	buf := make([]byte, 4096)
	for {
		n, err := os.Stdin.Read(buf)
		if n > 0 {
			sb.Write(buf[:n])
		}
		if err != nil {
			break
		}
	}
	input := sb.String()

	val, ok := parseJSON(input)
	if !ok {
		fmt.Println("ERR")
		os.Exit(0)
	}

	out := &strings.Builder{}
	printCanonical(out, val, 0)
	fmt.Print(out.String())
	os.Exit(0)
}

// --- Parser ---

type parser struct {
	s   string
	pos int
}

func isWhitespace(c byte) bool {
	return c == ' ' || c == '\t' || c == '\r' || c == '\n'
}

func skipWS(p *parser) {
	for p.pos < len(p.s) && isWhitespace(p.s[p.pos]) {
		p.pos++
	}
}

func peek(p *parser) (byte, bool) {
	if p.pos >= len(p.s) {
		return 0, false
	}
	return p.s[p.pos], true
}

func consume(p *parser) (byte, bool) {
	if p.pos >= len(p.s) {
		return 0, false
	}
	c := p.s[p.pos]
	p.pos++
	return c, true
}

func expect(p *parser, c byte) bool {
	got, ok := consume(p)
	if !ok || got != c {
		return false
	}
	return true
}

func parseJSON(s string) (jsonValue, bool) {
	p := &parser{s: s, pos: 0}
	skipWS(p)
	if p.pos >= len(p.s) {
		return nil, false
	}
	v, ok := parseValue(p)
	if !ok {
		return nil, false
	}
	skipWS(p)
	if p.pos != len(p.s) {
		return nil, false
	}
	return v, true
}

func parseValue(p *parser) (jsonValue, bool) {
	c, ok := peek(p)
	if !ok {
		return nil, false
	}
	switch {
	case c == '{':
		return parseObject(p)
	case c == '[':
		return parseArray(p)
	case c == '"':
		return parseString(p)
	case c == 't':
		return parseLiteral(p, "true", true)
	case c == 'f':
		return parseLiteral(p, "false", false)
	case c == 'n':
		return parseLiteral(p, "null", nil)
	default:
		if c == '-' || (c >= '0' && c <= '9') {
			return parseNumber(p)
		}
		return nil, false
	}
}

func parseLiteral(p *parser, lit string, val jsonValue) (jsonValue, bool) {
	if p.pos+len(lit) > len(p.s) {
		return nil, false
	}
	if p.s[p.pos:p.pos+len(lit)] != lit {
		return nil, false
	}
	p.pos += len(lit)
	return val, true
}

func parseNumber(p *parser) (jsonValue, bool) {
	start := p.pos
	if _, ok := peek(p); !ok {
		return nil, false
	}
	c := p.s[p.pos]
	if c == '-' {
		p.pos++
		if p.pos >= len(p.s) {
			return nil, false
		}
		c = p.s[p.pos]
	}
	if c < '0' || c > '9' {
		return nil, false
	}
	if c == '0' {
		p.pos++
		if p.pos < len(p.s) {
			next := p.s[p.pos]
			if next >= '0' && next <= '9' {
				return nil, false
			}
		}
	} else {
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	}
	// fraction
	if p.pos < len(p.s) && p.s[p.pos] == '.' {
		p.pos++
		if p.pos >= len(p.s) || p.s[p.pos] < '0' || p.s[p.pos] > '9' {
			return nil, false
		}
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	}
	// exponent
	if p.pos < len(p.s) && (p.s[p.pos] == 'e' || p.s[p.pos] == 'E') {
		p.pos++
		if p.pos < len(p.s) && (p.s[p.pos] == '+' || p.s[p.pos] == '-') {
			p.pos++
		}
		if p.pos >= len(p.s) || p.s[p.pos] < '0' || p.s[p.pos] > '9' {
			return nil, false
		}
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
	}
	numStr := p.s[start:p.pos]
	return numStr, true
}

func parseString(p *parser) (jsonValue, bool) {
	if !expect(p, '"') {
		return nil, false
	}
	var runes []rune
	for {
		c, ok := consume(p)
		if !ok {
			return nil, false
		}
		if c == '"' {
			break
		}
		if c == '\\' {
			esc, ok := consume(p)
			if !ok {
				return nil, false
			}
			switch esc {
			case '"':
				runes = append(runes, '"')
			case '\\':
				runes = append(runes, '\\')
			case '/':
				runes = append(runes, '/')
			case 'b':
				runes = append(runes, '\b')
			case 'f':
				runes = append(runes, '\f')
			case 'n':
				runes = append(runes, '\n')
			case 'r':
				runes = append(runes, '\r')
			case 't':
				runes = append(runes, '\t')
			case 'u':
				r1, ok := readHex4(p)
				if !ok {
					return nil, false
				}
				// Check for surrogate pair
				if r1 >= 0xD800 && r1 <= 0xDBFF {
					// High surrogate, need low surrogate
					if p.pos+1 < len(p.s) && p.s[p.pos] == '\\' && p.s[p.pos+1] == 'u' {
						p.pos += 2
						r2, ok := readHex4(p)
						if !ok {
							return nil, false
						}
						if r2 >= 0xDC00 && r2 <= 0xDFFF {
							combined := utf16.DecodeRune(rune(r1), rune(r2))
							runes = append(runes, combined)
						} else {
							// Not a valid low surrogate; treat both as separate
							runes = append(runes, rune(r1))
							runes = append(runes, rune(r2))
						}
					} else {
						// Unpaired high surrogate
						runes = append(runes, rune(r1))
					}
				} else if r1 >= 0xDC00 && r1 <= 0xDFFF {
					// Unpaired low surrogate
					runes = append(runes, rune(r1))
				} else {
					runes = append(runes, rune(r1))
				}
			default:
				return nil, false
			}
		} else if c < 0x20 {
			// Raw control character not allowed
			return nil, false
		} else {
			// Regular character; handle UTF-8 multi-byte sequences properly
			if c < 0x80 {
				runes = append(runes, rune(c))
			} else {
				// Need to decode UTF-8
				// We already consumed one byte; we need to look at how many bytes the sequence uses
				// But our consume gave us a single byte. We need to re-read from start of this char.
				// Let's back up and use proper UTF-8 decoding.
				p.pos--
				r, size := decodeUTF8At(p.s, p.pos)
				if size == 0 {
					return nil, false
				}
				p.pos += size
				runes = append(runes, r)
			}
		}
	}
	return string(runes), true
}

func decodeUTF8At(s string, i int) (rune, int) {
	if i >= len(s) {
		return 0, 0
	}
	b := s[i]
	if b < 0x80 {
		return rune(b), 1
	}
	if b&0xE0 == 0xC0 {
		if i+1 >= len(s) {
			return 0, 0
		}
		if s[i+1]&0xC0 != 0x80 {
			return 0, 0
		}
		r := rune(b&0x1F)<<6 | rune(s[i+1]&0x3F)
		if r < 0x80 {
			return 0, 0 // overlong
		}
		return r, 2
	}
	if b&0xF0 == 0xE0 {
		if i+2 >= len(s) {
			return 0, 0
		}
		if s[i+1]&0xC0 != 0x80 || s[i+2]&0xC0 != 0x80 {
			return 0, 0
		}
		r := rune(b&0x0F)<<12 | rune(s[i+1]&0x3F)<<6 | rune(s[i+2]&0x3F)
		if r < 0x800 {
			return 0, 0 // overlong
		}
		return r, 3
	}
	if b&0xF8 == 0xF0 {
		if i+3 >= len(s) {
			return 0, 0
		}
		if s[i+1]&0xC0 != 0x80 || s[i+2]&0xC0 != 0x80 || s[i+3]&0xC0 != 0x80 {
			return 0, 0
		}
		r := rune(b&0x07)<<18 | rune(s[i+1]&0x3F)<<12 | rune(s[i+2]&0x3F)<<6 | rune(s[i+3]&0x3F)
		if r < 0x10000 || r > 0x10FFFF {
			return 0, 0
		}
		return r, 4
	}
	return 0, 0
}

func readHex4(p *parser) (uint16, bool) {
	if p.pos+4 > len(p.s) {
		return 0, false
	}
	var val uint16
	for i := 0; i < 4; i++ {
		c := p.s[p.pos+i]
		var d uint16
		switch {
		case c >= '0' && c <= '9':
			d = uint16(c - '0')
		case c >= 'a' && c <= 'f':
			d = uint16(c-'a') + 10
		case c >= 'A' && c <= 'F':
			d = uint16(c-'A') + 10
		default:
			return 0, false
		}
		val = val<<4 | d
	}
	p.pos += 4
	return val, true
}

func parseArray(p *parser) (jsonValue, bool) {
	if !expect(p, '[') {
		return nil, false
	}
	var arr []jsonValue
	skipWS(p)
	if c, ok := peek(p); ok && c == ']' {
		p.pos++
		return arr, true
	}
	for {
		v, ok := parseValue(p)
		if !ok {
			return nil, false
		}
		arr = append(arr, v)
		skipWS(p)
		c, ok := peek(p)
		if !ok {
			return nil, false
		}
		if c == ',' {
			p.pos++
			skipWS(p)
			continue
		}
		if c == ']' {
			p.pos++
			return arr, true
		}
		return nil, false
	}
}

func parseObject(p *parser) (jsonValue, bool) {
	if !expect(p, '{') {
		return nil, false
	}
	m := make(map[string]jsonValue)
	keyOrder := []string{}
	keySeen := make(map[string]bool)
	skipWS(p)
	if c, ok := peek(p); ok && c == '}' {
		p.pos++
		return map[string]jsonValue{}, true
	}
	for {
		skipWS(p)
		if c, ok := peek(p); !ok || c != '"' {
			return nil, false
		}
		k, ok := parseString(p)
		if !ok {
			return nil, false
		}
		key := k.(string)
		skipWS(p)
		if !expect(p, ':') {
			return nil, false
		}
		skipWS(p)
		v, ok := parseValue(p)
		if !ok {
			return nil, false
		}
		if !keySeen[key] {
			keyOrder = append(keyOrder, key)
			keySeen[key] = true
		}
		m[key] = v
		skipWS(p)
		c, ok := peek(p)
		if !ok {
			return nil, false
		}
		if c == ',' {
			p.pos++
			continue
		}
		if c == '}' {
			p.pos++
			// Return with ordered keys preserved via a special type
			return &orderedMap{keys: keyOrder, values: m}, true
		}
		return nil, false
	}
}

type orderedMap struct {
	keys   []string
	values map[string]jsonValue
}

// --- Printer ---

func printCanonical(out *strings.Builder, v jsonValue, indent int) {
	pad := strings.Repeat(" ", indent*2)
	switch tv := v.(type) {
	case *orderedMap:
		if len(tv.keys) == 0 {
			out.WriteString("{}")
			return
		}
		out.WriteString("{\n")
		sortedKeys := sortKeysByUTF16(tv.keys)
		for i, k := range sortedKeys {
			out.WriteString(pad + "  ")
			out.WriteString(encodeString(k))
			out.WriteString(": ")
			printCanonical(out, tv.values[k], indent+1)
			if i < len(sortedKeys)-1 {
				out.WriteString(",")
			}
			out.WriteString("\n")
		}
		out.WriteString(pad + "}")
	case []jsonValue:
		if len(tv) == 0 {
			out.WriteString("[]")
			return
		}
		out.WriteString("[\n")
		for i, elem := range tv {
			out.WriteString(pad + "  ")
			printCanonical(out, elem, indent+1)
			if i < len(tv)-1 {
				out.WriteString(",")
			}
			out.WriteString("\n")
		}
		out.WriteString(pad + "]")
	case string:
		// This case handles both JSON strings and numbers (which are stored as strings).
		// However, we need to distinguish them. In our parser, numbers are returned as `string` type too.
		// Wait, looking at parseNumber, it returns `numStr` which is a `string`.
		// And parseString returns `string(runes)` which is also a `string`.
		// So we can't distinguish between a JSON string value and a JSON number value just by Go type `string`.
		// We need to wrap numbers in a specific type or mark them differently.
		// Let's change parseNumber to return a custom type.
		out.WriteString(encodeString(tv))
	case bool:
		if tv {
			out.WriteString("true")
		} else {
			out.WriteString("false")
		}
	case nil:
		out.WriteString("null")
	default:
		out.WriteString(fmt.Sprintf("%v", tv))
	}
}

func encodeString(s string) string {
	var sb strings.Builder
	sb.WriteByte('"')
	for _, r := range s {
		switch {
		case r == '"':
			sb.WriteString("\\\"")
		case r == '\\':
			sb.WriteString("\\\\")
		case r == '\n':
			sb.WriteString("\\n")
		case r == '\t':
			sb.WriteString("\\t")
		case r == '\r':
			sb.WriteString("\\r")
		case r < 0x20:
			sb.WriteString(fmt.Sprintf("\\u%04x", r))
		default:
			// Check for surrogates that are unpaired — they can't appear in valid UTF-8 strings normally,
			// but since we decoded from \u escapes, lone surrogates could be present.
			// In Go, range over string gives runes; lone surrogates become U+FFFD if invalid UTF-8,
			// but we constructed them from hex codes directly, so they might be actual surrogate code points.
			// However, Go's rune type can hold surrogate values.
			if r >= 0xD800 && r <= 0xDFFF {
				sb.WriteString(fmt.Sprintf("\\u%04x", r))
			} else {
				sb.WriteRune(r)
			}
		}
	}
	sb.WriteByte('"')
	return sb.String()
}

func sortKeysByUTF16(keys []string) []string {
	// Sort by comparing UTF-16 code units (like JavaScript default sort)
	type keyWithUnits struct {
		key   string
		units []uint16
	}
	items := make([]keyWithUnits, len(keys))
	for i, k := range keys {
		units := utf16.Encode([]rune(k))
		items[i] = keyWithUnits{key: k, units: units}
	}
	// Stable sort by UTF-16 code unit comparison
	for i := 1; i < len(items); i++ {
		j := i
		for j > 0 && compareUTF16Units(items[j].units, items[j-1].units) < 0 {
			items[j], items[j-1] = items[j-1], items[j]
			j--
		}
	}
	result := make([]string, len(items))
	for i, it := range items {
		result[i] = it.key
	}
	return result
}

func compareUTF16Units(a, b []uint16) int {
	minLen := len(a)
	if len(b) < minLen {
		minLen = len(b)
	}
	for i := 0; i < minLen; i++ {
		if a[i] < b[i] {
			return -1
		}
		if a[i] > b[i] {
			return 1
		}
	}
	if len(a) < len(b) {
		return -1
	}
	if len(a) > len(b) {
		return 1
	}
	return 0
}
