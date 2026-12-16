import sys
import json


class Invalid(Exception):
    pass


def parse(text):
    # Recursive descent parser for strict JSON.
    n = len(text)
    i = 0

    def skip_ws():
        nonlocal i
        while i < n and text[i] in ' \t\r\n':
            i += 1

    def parse_value():
        nonlocal i
        skip_ws()
        if i >= n:
            raise Invalid()
        c = text[i]
        if c == '{':
            return parse_object()
        if c == '[':
            return parse_array()
        if c == '"':
            return ('str', parse_string())
        if c == '-' or ('0' <= c <= '9'):
            return ('num', parse_number())
        if text.startswith('true', i):
            i += 4
            return ('lit', 'true')
        if text.startswith('false', i):
            i += 5
            return ('lit', 'false')
        if text.startswith('null', i):
            i += 4
            return ('lit', 'null')
        raise Invalid()

    def parse_object():
        nonlocal i
        i += 1  # {
        skip_ws()
        members = {}
        if i < n and text[i] == '}':
            i += 1
            return ('obj', members)
        while True:
            skip_ws()
            if i >= n or text[i] != '"':
                raise Invalid()
            key = parse_string()
            skip_ws()
            if i >= n or text[i] != ':':
                raise Invalid()
            i += 1
            val = parse_value()
            members[key] = val
            skip_ws()
            if i >= n:
                raise Invalid()
            if text[i] == ',':
                i += 1
                continue
            elif text[i] == '}':
                i += 1
                return ('obj', members)
            else:
                raise Invalid()

    def parse_array():
        nonlocal i
        i += 1  # [
        skip_ws()
        items = []
        if i < n and text[i] == ']':
            i += 1
            return ('arr', items)
        while True:
            val = parse_value()
            items.append(val)
            skip_ws()
            if i >= n:
                raise Invalid()
            if text[i] == ',':
                i += 1
                continue
            elif text[i] == ']':
                i += 1
                return ('arr', items)
            else:
                raise Invalid()

    def parse_number():
        nonlocal i
        start = i
        if i < n and text[i] == '-':
            i += 1
        # int part
        if i >= n:
            raise Invalid()
        c = text[i]
        if c == '0':
            i += 1
        elif '1' <= c <= '9':
            i += 1
            while i < n and '0' <= text[i] <= '9':
                i += 1
        else:
            raise Invalid()
        # frac
        if i < n and text[i] == '.':
            i += 1
            if i >= n or not ('0' <= text[i] <= '9'):
                raise Invalid()
            while i < n and '0' <= text[i] <= '9':
                i += 1
        # exp
        if i < n and text[i] in 'eE':
            i += 1
            if i < n and text[i] in '+-':
                i += 1
            if i >= n or not ('0' <= text[i] <= '9'):
                raise Invalid()
            while i < n and '0' <= text[i] <= '9':
                i += 1
        return text[start:i]

    def parse_string():
        nonlocal i
        # text[i] == '"'
        i += 1
        out = []
        while True:
            if i >= n:
                raise Invalid()
            c = text[i]
            if c == '"':
                i += 1
                return ''.join(out)
            if c == '\\':
                i += 1
                if i >= n:
                    raise Invalid()
                e = text[i]
                if e == '"':
                    out.append('"')
                    i += 1
                elif e == '\\':
                    out.append('\\')
                    i += 1
                elif e == '/':
                    out.append('/')
                    i += 1
                elif e == 'b':
                    out.append('\b')
                    i += 1
                elif e == 'f':
                    out.append('\f')
                    i += 1
                elif e == 'n':
                    out.append('\n')
                    i += 1
                elif e == 'r':
                    out.append('\r')
                    i += 1
                elif e == 't':
                    out.append('\t')
                    i += 1
                elif e == 'u':
                    i += 1
                    cp = read_hex4()
                    if 0xD800 <= cp <= 0xDBFF:
                        # try to read low surrogate
                        if i + 1 < n and text[i] == '\\' and text[i+1] == 'u':
                            save = i
                            i += 2
                            try:
                                lo = read_hex4()
                            except Invalid:
                                i = save
                                out.append(chr(cp))
                                continue
                            if 0xDC00 <= lo <= 0xDFFF:
                                combined = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                                out.append(chr(combined))
                            else:
                                # not a low surrogate; output unpaired high, rewind
                                i = save
                                out.append(chr(cp))
                        else:
                            out.append(chr(cp))
                    elif 0xDC00 <= cp <= 0xDFFF:
                        # unpaired low surrogate; keep as is (will be escaped on output)
                        out.append(chr(cp))
                    else:
                        out.append(chr(cp))
                else:
                    raise Invalid()
            elif ord(c) < 0x20:
                raise Invalid()
            else:
                out.append(c)
                i += 1

    def read_hex4():
        nonlocal i
        if i + 4 > n:
            raise Invalid()
        s = text[i:i+4]
        for ch in s:
            if not (('0' <= ch <= '9') or ('a' <= ch <= 'f') or ('A' <= ch <= 'F')):
                raise Invalid()
        i += 4
        return int(s, 16)

    skip_ws()
    val = parse_value()
    skip_ws()
    if i != n:
        raise Invalid()
    return val


def utf16_key(s):
    # Sort key comparing UTF-16 code units (big-endian).
    # Encode to UTF-16BE; surrogates encoded via surrogatepass.
    b = s.encode('utf-16-be', 'surrogatepass')
    # Return tuple of 16-bit units
    return tuple((b[j] << 8) | b[j+1] for j in range(0, len(b), 2))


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
    kind = val[0]
    if kind == 'str':
        return encode_string(val[1])
    if kind == 'num':
        return val[1]
    if kind == 'lit':
        return val[1]
    if kind == 'obj':
        members = val[1]
        if not members:
            return '{}'
        keys = sorted(members.keys(), key=utf16_key)
        pad = '  ' * (indent + 1)
        lines = []
        for k in keys:
            lines.append(pad + encode_string(k) + ': ' + render(members[k], indent + 1))
        return '{\n' + ',\n'.join(lines) + '\n' + ('  ' * indent) + '}'
    if kind == 'arr':
        items = val[1]
        if not items:
            return '[]'
        pad = '  ' * (indent + 1)
        lines = [pad + render(x, indent + 1) for x in items]
        return '[\n' + ',\n'.join(lines) + '\n' + ('  ' * indent) + ']'
    raise Invalid()


def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write('ERR\n')
        return
    try:
        val = parse(text)
    except (Invalid, RecursionError):
        sys.stdout.write('ERR\n')
        return
    try:
        result = render(val, 0)
    except Exception:
        sys.stdout.write('ERR\n')
        return
    sys.stdout.write(result + '\n')


if __name__ == '__main__':
    main()
