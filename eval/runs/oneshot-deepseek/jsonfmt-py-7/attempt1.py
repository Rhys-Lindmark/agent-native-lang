import sys
import json
import math

class ParseError(Exception):
    pass

def parse_json(s):
    pos = 0
    n = len(s)

    def skip_ws():
        nonlocal pos
        while pos < n and s[pos] in ' \t\r\n':
            pos += 1

    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= n:
            raise ParseError()
        c = s[pos]
        if c == '{':
            return parse_object()
        elif c == '[':
            return parse_array()
        elif c == '"':
            return ('string', parse_string())
        elif c == 't':
            if s[pos:pos+4] == 'true':
                pos += 4
                return ('true',)
            raise ParseError()
        elif c == 'f':
            if s[pos:pos+5] == 'false':
                pos += 5
                return ('false',)
            raise ParseError()
        elif c == 'n':
            if s[pos:pos+4] == 'null':
                pos += 4
                return ('null',)
            raise ParseError()
        elif c == '-' or c.isdigit():
            return parse_number()
        else:
            raise ParseError()

    def parse_object():
        nonlocal pos
        pos += 1  # {
        skip_ws()
        members = []
        if pos < n and s[pos] == '}':
            pos += 1
            return ('object', members)
        while True:
            skip_ws()
            if pos >= n or s[pos] != '"':
                raise ParseError()
            key = parse_string()
            skip_ws()
            if pos >= n or s[pos] != ':':
                raise ParseError()
            pos += 1
            val = parse_value()
            members.append((key, val))
            skip_ws()
            if pos >= n:
                raise ParseError()
            if s[pos] == ',':
                pos += 1
                continue
            elif s[pos] == '}':
                pos += 1
                return ('object', members)
            else:
                raise ParseError()

    def parse_array():
        nonlocal pos
        pos += 1  # [
        skip_ws()
        elements = []
        if pos < n and s[pos] == ']':
            pos += 1
            return ('array', elements)
        while True:
            val = parse_value()
            elements.append(val)
            skip_ws()
            if pos >= n:
                raise ParseError()
            if s[pos] == ',':
                pos += 1
                continue
            elif s[pos] == ']':
                pos += 1
                return ('array', elements)
            else:
                raise ParseError()

    def parse_string():
        nonlocal pos
        pos += 1  # opening quote
        chars = []
        while True:
            if pos >= n:
                raise ParseError()
            c = s[pos]
            if c == '"':
                pos += 1
                return ''.join(chars)
            elif c == '\\':
                pos += 1
                if pos >= n:
                    raise ParseError()
                esc = s[pos]
                if esc == '"':
                    chars.append('"')
                    pos += 1
                elif esc == '\\':
                    chars.append('\\')
                    pos += 1
                elif esc == '/':
                    chars.append('/')
                    pos += 1
                elif esc == 'b':
                    chars.append('\b')
                    pos += 1
                elif esc == 'f':
                    chars.append('\f')
                    pos += 1
                elif esc == 'n':
                    chars.append('\n')
                    pos += 1
                elif esc == 'r':
                    chars.append('\r')
                    pos += 1
                elif esc == 't':
                    chars.append('\t')
                    pos += 1
                elif esc == 'u':
                    pos += 1
                    if pos + 4 > n:
                        raise ParseError()
                    hexs = s[pos:pos+4]
                    for h in hexs:
                        if h not in '0123456789abcdefABCDEF':
                            raise ParseError()
                    code = int(hexs, 16)
                    pos += 4
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate, try to pair
                        if pos + 6 <= n and s[pos] == '\\' and s[pos+1] == 'u':
                            hexs2 = s[pos+2:pos+6]
                            valid = True
                            for h in hexs2:
                                if h not in '0123456789abcdefABCDEF':
                                    valid = False
                                    break
                            if valid:
                                code2 = int(hexs2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    chars.append(chr(combined))
                                    pos += 6
                                    continue
                        # unpaired high surrogate
                        chars.append(chr(code))
                    elif 0xDC00 <= code <= 0xDFFF:
                        # unpaired low surrogate
                        chars.append(chr(code))
                    else:
                        chars.append(chr(code))
                else:
                    raise ParseError()
            elif ord(c) < 0x20:
                raise ParseError()
            else:
                chars.append(c)
                pos += 1

    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and s[pos] == '-':
            pos += 1
        if pos >= n:
            raise ParseError()
        if s[pos] == '0':
            pos += 1
            if pos < n and s[pos].isdigit():
                raise ParseError()
        elif s[pos] in '123456789':
            pos += 1
            while pos < n and s[pos].isdigit():
                pos += 1
        else:
            raise ParseError()
        if pos < n and s[pos] == '.':
            pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ParseError()
            while pos < n and s[pos].isdigit():
                pos += 1
        if pos < n and s[pos] in 'eE':
            pos += 1
            if pos < n and s[pos] in '+-':
                pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ParseError()
            while pos < n and s[pos].isdigit():
                pos += 1
        return ('number', s[start:pos])

    skip_ws()
    if pos >= n:
        raise ParseError()
    val = parse_value()
    skip_ws()
    if pos != n:
        raise ParseError()
    return val

def utf16_key(k):
    # Convert string to list of UTF-16 code units for sorting
    result = []
    for ch in k:
        cp = ord(ch)
        if cp < 0x10000:
            result.append(cp)
        else:
            cp -= 0x10000
            result.append(0xD800 + (cp >> 10))
            result.append(0xDC00 + (cp & 0x3FF))
    return result

def encode_string(s):
    out = ['"']
    for ch in s:
        cp = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == '\\':
            out.append('\\\\')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\r':
            out.append('\\r')
        elif cp < 0x20:
            out.append('\\u%04x' % cp)
        elif 0xD800 <= cp <= 0xDFFF:
            out.append('\\u%04x' % cp)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)

def render(val, indent):
    typ = val[0]
    if typ == 'true':
        return 'true'
    elif typ == 'false':
        return 'false'
    elif typ == 'null':
        return 'null'
    elif typ == 'number':
        return val[1]
    elif typ == 'string':
        return encode_string(val[1])
    elif typ == 'array':
        elements = val[1]
        if not elements:
            return '[]'
        inner = '  ' * (indent + 1)
        lines = ['[']
        for i, e in enumerate(elements):
            line = inner + render(e, indent + 1)
            if i < len(elements) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + ']')
        return '\n'.join(lines)
    elif typ == 'object':
        members = val[1]
        if not members:
            return '{}'
        # last wins
        d = {}
        for k, v in members:
            d[k] = v
        keys = sorted(d.keys(), key=utf16_key)
        inner = '  ' * (indent + 1)
        lines = ['{']
        for i, k in enumerate(keys):
            line = inner + encode_string(k) + ': ' + render(d[k], indent + 1)
            if i < len(keys) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + '}')
        return '\n'.join(lines)
    else:
        raise ParseError()

def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        print('ERR')
        return
    try:
        val = parse_json(text)
    except ParseError:
        print('ERR')
        return
    try:
        result = render(val, 0)
    except ParseError:
        print('ERR')
        return
    sys.stdout.write(result + '\n')

if __name__ == '__main__':
    main()
