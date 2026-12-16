import sys
import json
import re

def parse_json(s):
    # We need a strict parser that keeps number text exactly.
    # We'll implement a recursive descent parser.
    n = len(s)
    pos = 0

    def skip_ws():
        nonlocal pos
        while pos < n and s[pos] in ' \t\r\n':
            pos += 1

    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= n:
            raise ValueError("unexpected end")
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
                return ('literal', 'true')
            raise ValueError("bad literal")
        elif c == 'f':
            if s[pos:pos+5] == 'false':
                pos += 5
                return ('literal', 'false')
            raise ValueError("bad literal")
        elif c == 'n':
            if s[pos:pos+4] == 'null':
                pos += 4
                return ('literal', 'null')
            raise ValueError("bad literal")
        elif c == '-' or c.isdigit():
            return ('number', parse_number())
        else:
            raise ValueError("unexpected char")

    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and s[pos] == '-':
            pos += 1
        if pos >= n:
            raise ValueError("bad number")
        # int part
        if s[pos] == '0':
            pos += 1
            if pos < n and s[pos].isdigit():
                raise ValueError("leading zero")
        elif s[pos].isdigit():
            while pos < n and s[pos].isdigit():
                pos += 1
        else:
            raise ValueError("bad number")
        # frac
        if pos < n and s[pos] == '.':
            pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ValueError("bad frac")
            while pos < n and s[pos].isdigit():
                pos += 1
        # exp
        if pos < n and s[pos] in 'eE':
            pos += 1
            if pos < n and s[pos] in '+-':
                pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ValueError("bad exp")
            while pos < n and s[pos].isdigit():
                pos += 1
        return s[start:pos]

    def parse_string():
        nonlocal pos
        # assumes s[pos] == '"'
        pos += 1
        chars = []
        while True:
            if pos >= n:
                raise ValueError("unterminated string")
            c = s[pos]
            if c == '"':
                pos += 1
                return ''.join(chars)
            elif c == '\\':
                pos += 1
                if pos >= n:
                    raise ValueError("bad escape")
                e = s[pos]
                if e == '"':
                    chars.append('"')
                    pos += 1
                elif e == '\\':
                    chars.append('\\')
                    pos += 1
                elif e == '/':
                    chars.append('/')
                    pos += 1
                elif e == 'b':
                    chars.append('\b')
                    pos += 1
                elif e == 'f':
                    chars.append('\f')
                    pos += 1
                elif e == 'n':
                    chars.append('\n')
                    pos += 1
                elif e == 'r':
                    chars.append('\r')
                    pos += 1
                elif e == 't':
                    chars.append('\t')
                    pos += 1
                elif e == 'u':
                    pos += 1
                    if pos + 4 > n:
                        raise ValueError("bad unicode escape")
                    hexs = s[pos:pos+4]
                    if not re.fullmatch(r'[0-9a-fA-F]{4}', hexs):
                        raise ValueError("bad unicode escape")
                    code = int(hexs, 16)
                    pos += 4
                    # surrogate pair handling
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate, must be followed by low surrogate
                        if pos + 6 <= n and s[pos] == '\\' and s[pos+1] == 'u':
                            hexs2 = s[pos+2:pos+6]
                            if re.fullmatch(r'[0-9a-fA-F]{4}', hexs2):
                                code2 = int(hexs2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    # valid pair
                                    combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    chars.append(chr(combined))
                                    pos += 6
                                    continue
                        # unpaired high surrogate: keep as surrogate (will be escaped on output)
                        chars.append(chr(code))
                    elif 0xDC00 <= code <= 0xDFFF:
                        # unpaired low surrogate
                        chars.append(chr(code))
                    else:
                        chars.append(chr(code))
                else:
                    raise ValueError("bad escape")
            elif ord(c) < 0x20:
                raise ValueError("raw control char")
            else:
                chars.append(c)
                pos += 1

    def parse_object():
        nonlocal pos
        pos += 1  # skip {
        obj = {}
        skip_ws()
        if pos < n and s[pos] == '}':
            pos += 1
            return ('object', obj)
        while True:
            skip_ws()
            if pos >= n or s[pos] != '"':
                raise ValueError("expected key")
            key = parse_string()
            skip_ws()
            if pos >= n or s[pos] != ':':
                raise ValueError("expected colon")
            pos += 1
            val = parse_value()
            obj[key] = val
            skip_ws()
            if pos >= n:
                raise ValueError("unterminated object")
            if s[pos] == ',':
                pos += 1
                continue
            elif s[pos] == '}':
                pos += 1
                return ('object', obj)
            else:
                raise ValueError("expected , or }")

    def parse_array():
        nonlocal pos
        pos += 1  # skip [
        arr = []
        skip_ws()
        if pos < n and s[pos] == ']':
            pos += 1
            return ('array', arr)
        while True:
            val = parse_value()
            arr.append(val)
            skip_ws()
            if pos >= n:
                raise ValueError("unterminated array")
            if s[pos] == ',':
                pos += 1
                continue
            elif s[pos] == ']':
                pos += 1
                return ('array', arr)
            else:
                raise ValueError("expected , or ]")

    skip_ws()
    val = parse_value()
    skip_ws()
    if pos != n:
        raise ValueError("trailing garbage")
    return val

def escape_string(s):
    out = []
    for ch in s:
        o = ord(ch)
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
        elif o < 0x20 or (0xD800 <= o <= 0xDFFF):
            out.append('\\u%04x' % o)
        else:
            out.append(ch)
    return ''.join(out)

def format_value(val, indent):
    kind = val[0]
    if kind == 'literal':
        return val[1]
    elif kind == 'number':
        return val[1]
    elif kind == 'string':
        return '"' + escape_string(val[1]) + '"'
    elif kind == 'array':
        arr = val[1]
        if not arr:
            return '[]'
        pad = '  ' * (indent + 1)
        endpad = '  ' * indent
        items = [pad + format_value(v, indent + 1) for v in arr]
        return '[\n' + ',\n'.join(items) + '\n' + endpad + ']'
    elif kind == 'object':
        obj = val[1]
        if not obj:
            return '{}'
        # sort keys by UTF-16 code units
        def utf16_key(k):
            return k.encode('utf-16-be', 'surrogatepass')
        keys = sorted(obj.keys(), key=utf16_key)
        pad = '  ' * (indent + 1)
        endpad = '  ' * indent
        items = []
        for k in keys:
            items.append(pad + '"' + escape_string(k) + '": ' + format_value(obj[k], indent + 1))
        return '{\n' + ',\n'.join(items) + '\n' + endpad + '}'
    else:
        raise ValueError("unknown kind")

def main():
    data = sys.stdin.buffer.read()
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        print("ERR")
        return
    try:
        val = parse_json(s)
    except (ValueError, RecursionError):
        print("ERR")
        return
    try:
        result = format_value(val, 0)
    except Exception:
        print("ERR")
        return
    sys.stdout.write(result + '\n')

if __name__ == '__main__':
    main()
