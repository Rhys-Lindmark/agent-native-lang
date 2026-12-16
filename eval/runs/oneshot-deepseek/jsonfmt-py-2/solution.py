import sys
import json

def parse_json(s):
    # We'll implement a strict JSON parser manually to control number text and validity.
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
            raise ValueError
        c = s[pos]
        if c == '{':
            return parse_object()
        elif c == '[':
            return parse_array()
        elif c == '"':
            return parse_string()
        elif c == 't':
            if s[pos:pos+4] == 'true':
                pos += 4
                return ('lit', 'true')
            raise ValueError
        elif c == 'f':
            if s[pos:pos+5] == 'false':
                pos += 5
                return ('lit', 'false')
            raise ValueError
        elif c == 'n':
            if s[pos:pos+4] == 'null':
                pos += 4
                return ('lit', 'null')
            raise ValueError
        elif c == '-' or c.isdigit():
            return parse_number()
        else:
            raise ValueError

    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and s[pos] == '-':
            pos += 1
        if pos >= n or not s[pos].isdigit():
            raise ValueError
        if s[pos] == '0':
            pos += 1
            if pos < n and s[pos].isdigit():
                raise ValueError
        else:
            while pos < n and s[pos].isdigit():
                pos += 1
        if pos < n and s[pos] == '.':
            pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ValueError
            while pos < n and s[pos].isdigit():
                pos += 1
        if pos < n and s[pos] in 'eE':
            pos += 1
            if pos < n and s[pos] in '+-':
                pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ValueError
            while pos < n and s[pos].isdigit():
                pos += 1
        return ('num', s[start:pos])

    def parse_string():
        nonlocal pos
        # s[pos] == '"'
        pos += 1
        chars = []
        while True:
            if pos >= n:
                raise ValueError
            c = s[pos]
            if c == '"':
                pos += 1
                break
            elif c == '\\':
                pos += 1
                if pos >= n:
                    raise ValueError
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
                        raise ValueError
                    hexs = s[pos:pos+4]
                    for ch in hexs:
                        if ch not in '0123456789abcdefABCDEF':
                            raise ValueError
                    code = int(hexs, 16)
                    pos += 4
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate, try to pair
                        if pos + 6 <= n and s[pos] == '\\' and s[pos+1] == 'u':
                            hexs2 = s[pos+2:pos+6]
                            ok = all(ch in '0123456789abcdefABCDEF' for ch in hexs2)
                            if ok:
                                code2 = int(hexs2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    pos += 6
                                    cp = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    chars.append(chr(cp))
                                    continue
                        # unpaired high surrogate
                        chars.append(chr(code))
                    elif 0xDC00 <= code <= 0xDFFF:
                        # unpaired low surrogate
                        chars.append(chr(code))
                    else:
                        chars.append(chr(code))
                else:
                    raise ValueError
            elif ord(c) < 0x20:
                raise ValueError
            else:
                chars.append(c)
                pos += 1
        return ('str', ''.join(chars))

    def parse_array():
        nonlocal pos
        pos += 1  # '['
        skip_ws()
        arr = []
        if pos < n and s[pos] == ']':
            pos += 1
            return ('arr', arr)
        while True:
            v = parse_value()
            arr.append(v)
            skip_ws()
            if pos >= n:
                raise ValueError
            if s[pos] == ',':
                pos += 1
                skip_ws()
                if pos < n and s[pos] == ']':
                    raise ValueError
            elif s[pos] == ']':
                pos += 1
                return ('arr', arr)
            else:
                raise ValueError

    def parse_object():
        nonlocal pos
        pos += 1  # '{'
        skip_ws()
        obj = {}
        if pos < n and s[pos] == '}':
            pos += 1
            return ('obj', obj)
        while True:
            skip_ws()
            if pos >= n or s[pos] != '"':
                raise ValueError
            key = parse_string()[1]
            skip_ws()
            if pos >= n or s[pos] != ':':
                raise ValueError
            pos += 1
            val = parse_value()
            obj[key] = val
            skip_ws()
            if pos >= n:
                raise ValueError
            if s[pos] == ',':
                pos += 1
                skip_ws()
                if pos < n and s[pos] == '}':
                    raise ValueError
            elif s[pos] == '}':
                pos += 1
                return ('obj', obj)
            else:
                raise ValueError

    skip_ws()
    if pos >= n:
        raise ValueError
    result = parse_value()
    skip_ws()
    if pos != n:
        raise ValueError
    return result


def utf16_key(s):
    # Sort by UTF-16 code units
    out = []
    for ch in s:
        cp = ord(ch)
        if cp > 0xFFFF:
            cp -= 0x10000
            hi = 0xD800 + (cp >> 10)
            lo = 0xDC00 + (cp & 0x3FF)
            out.append(hi)
            out.append(lo)
        else:
            out.append(cp)
    return out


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


def render(node, indent=0):
    t = node[0]
    if t == 'lit':
        return node[1]
    if t == 'num':
        return node[1]
    if t == 'str':
        return encode_string(node[1])
    if t == 'arr':
        arr = node[1]
        if not arr:
            return '[]'
        pad = '  ' * (indent + 1)
        items = [pad + render(v, indent + 1) for v in arr]
        return '[\n' + ',\n'.join(items) + '\n' + '  ' * indent + ']'
    if t == 'obj':
        obj = node[1]
        if not obj:
            return '{}'
        keys = sorted(obj.keys(), key=utf16_key)
        pad = '  ' * (indent + 1)
        items = [pad + encode_string(k) + ': ' + render(obj[k], indent + 1) for k in keys]
        return '{\n' + ',\n'.join(items) + '\n' + '  ' * indent + '}'
    raise ValueError


def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        print('ERR')
        return
    try:
        node = parse_json(text)
    except (ValueError, RecursionError):
        print('ERR')
        return
    try:
        out = render(node)
    except RecursionError:
        print('ERR')
        return
    sys.stdout.write(out + '\n')


if __name__ == '__main__':
    main()
