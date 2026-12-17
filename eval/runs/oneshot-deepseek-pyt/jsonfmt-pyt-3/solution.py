import sys
import json

def parse_json(text):
    """Parse a JSON document strictly per RFC 8259. Returns (ok, value) where
    value is a custom tree. Numbers are kept as ('num', raw_text).
    Strings as ('str', python_string)."""
    n = len(text)
    pos = 0

    def skip_ws():
        nonlocal pos
        while pos < n and text[pos] in ' \t\r\n':
            pos += 1

    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= n:
            raise ValueError("eof")
        c = text[pos]
        if c == '{':
            return parse_object()
        if c == '[':
            return parse_array()
        if c == '"':
            return ('str', parse_string())
        if c == 't':
            if text[pos:pos+4] == 'true':
                pos += 4
                return ('lit', 'true')
            raise ValueError("bad literal")
        if c == 'f':
            if text[pos:pos+5] == 'false':
                pos += 5
                return ('lit', 'false')
            raise ValueError("bad literal")
        if c == 'n':
            if text[pos:pos+4] == 'null':
                pos += 4
                return ('lit', 'null')
            raise ValueError("bad literal")
        if c == '-' or ('0' <= c <= '9'):
            return ('num', parse_number())
        raise ValueError("bad value")

    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and text[pos] == '-':
            pos += 1
        if pos >= n:
            raise ValueError("bad number")
        if text[pos] == '0':
            pos += 1
        elif '1' <= text[pos] <= '9':
            pos += 1
            while pos < n and '0' <= text[pos] <= '9':
                pos += 1
        else:
            raise ValueError("bad number")
        if pos < n and text[pos] == '.':
            pos += 1
            if pos >= n or not ('0' <= text[pos] <= '9'):
                raise ValueError("bad number")
            while pos < n and '0' <= text[pos] <= '9':
                pos += 1
        if pos < n and text[pos] in 'eE':
            pos += 1
            if pos < n and text[pos] in '+-':
                pos += 1
            if pos >= n or not ('0' <= text[pos] <= '9'):
                raise ValueError("bad number")
            while pos < n and '0' <= text[pos] <= '9':
                pos += 1
        return text[start:pos]

    def parse_string():
        nonlocal pos
        # assumes text[pos] == '"'
        pos += 1
        out = []
        while True:
            if pos >= n:
                raise ValueError("unterminated string")
            c = text[pos]
            if c == '"':
                pos += 1
                return ''.join(out)
            if c == '\\':
                pos += 1
                if pos >= n:
                    raise ValueError("bad escape")
                e = text[pos]
                if e == '"':
                    out.append('"'); pos += 1
                elif e == '\\':
                    out.append('\\'); pos += 1
                elif e == '/':
                    out.append('/'); pos += 1
                elif e == 'b':
                    out.append('\b'); pos += 1
                elif e == 'f':
                    out.append('\f'); pos += 1
                elif e == 'n':
                    out.append('\n'); pos += 1
                elif e == 'r':
                    out.append('\r'); pos += 1
                elif e == 't':
                    out.append('\t'); pos += 1
                elif e == 'u':
                    pos += 1
                    if pos + 4 > n:
                        raise ValueError("bad unicode escape")
                    hexs = text[pos:pos+4]
                    for h in hexs:
                        if h not in '0123456789abcdefABCDEF':
                            raise ValueError("bad unicode escape")
                    cp = int(hexs, 16)
                    pos += 4
                    if 0xD800 <= cp <= 0xDBFF:
                        # high surrogate, try low
                        if pos + 1 < n and text[pos] == '\\' and text[pos+1] == 'u':
                            if pos + 6 <= n:
                                hexs2 = text[pos+2:pos+6]
                                ok = True
                                for h in hexs2:
                                    if h not in '0123456789abcdefABCDEF':
                                        ok = False; break
                                if ok:
                                    cp2 = int(hexs2, 16)
                                    if 0xDC00 <= cp2 <= 0xDFFF:
                                        pos += 6
                                        combined = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                        out.append(chr(combined))
                                        continue
                        # unpaired high surrogate
                        out.append(chr(cp))
                    elif 0xDC00 <= cp <= 0xDFFF:
                        # unpaired low surrogate
                        out.append(chr(cp))
                    else:
                        out.append(chr(cp))
                else:
                    raise ValueError("bad escape")
            elif ord(c) < 0x20:
                raise ValueError("raw control char")
            else:
                out.append(c)
                pos += 1

    def parse_object():
        nonlocal pos
        pos += 1  # {
        members = {}
        order = []
        skip_ws()
        if pos < n and text[pos] == '}':
            pos += 1
            return ('obj', members)
        while True:
            skip_ws()
            if pos >= n or text[pos] != '"':
                raise ValueError("expected key")
            key = parse_string()
            skip_ws()
            if pos >= n or text[pos] != ':':
                raise ValueError("expected colon")
            pos += 1
            val = parse_value()
            if key not in members:
                order.append(key)
            members[key] = val
            skip_ws()
            if pos >= n:
                raise ValueError("eof in object")
            if text[pos] == ',':
                pos += 1
                continue
            elif text[pos] == '}':
                pos += 1
                return ('obj', members)
            else:
                raise ValueError("expected , or }")

    def parse_array():
        nonlocal pos
        pos += 1  # [
        items = []
        skip_ws()
        if pos < n and text[pos] == ']':
            pos += 1
            return ('arr', items)
        while True:
            val = parse_value()
            items.append(val)
            skip_ws()
            if pos >= n:
                raise ValueError("eof in array")
            if text[pos] == ',':
                pos += 1
                continue
            elif text[pos] == ']':
                pos += 1
                return ('arr', items)
            else:
                raise ValueError("expected , or ]")

    skip_ws()
    val = parse_value()
    skip_ws()
    if pos != n:
        raise ValueError("trailing garbage")
    return val


def utf16_key(s):
    """Return list of UTF-16 code units for comparing keys like JS default sort."""
    units = []
    for ch in s:
        cp = ord(ch)
        if cp < 0x10000:
            units.append(cp)
        else:
            cp -= 0x10000
            units.append(0xD800 + (cp >> 10))
            units.append(0xDC00 + (cp & 0x3FF))
    return units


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


def render(value, indent=0):
    kind = value[0]
    if kind == 'lit':
        return value[1]
    if kind == 'num':
        return value[1]
    if kind == 'str':
        return encode_string(value[1])
    if kind == 'obj':
        members = value[1]
        if not members:
            return '{}'
        keys = sorted(members.keys(), key=utf16_key)
        pad = '  ' * (indent + 1)
        lines = []
        for i, k in enumerate(keys):
            comma = ',' if i < len(keys) - 1 else ''
            lines.append(pad + encode_string(k) + ': ' + render(members[k], indent + 1) + comma)
        return '{\n' + '\n'.join(lines) + '\n' + '  ' * indent + '}'
    if kind == 'arr':
        items = value[1]
        if not items:
            return '[]'
        pad = '  ' * (indent + 1)
        lines = []
        for i, v in enumerate(items):
            comma = ',' if i < len(items) - 1 else ''
            lines.append(pad + render(v, indent + 1) + comma)
        return '[\n' + '\n'.join(lines) + '\n' + '  ' * indent + ']'
    raise ValueError("unknown node")


def canonicalize(text):
    try:
        val = parse_json(text)
    except (ValueError, RecursionError):
        return "ERR"
    return render(val)


def selftest():
    # basic
    assert canonicalize('{}') == '{}'
    assert canonicalize('[]') == '[]'
    assert canonicalize('true') == 'true'
    assert canonicalize('false') == 'false'
    assert canonicalize('null') == 'null'
    assert canonicalize('1.50') == '1.50'
    assert canonicalize('1e5') == '1e5'
    assert canonicalize('-0') == '-0'
    assert canonicalize('  42  ') == '42'
    # numbers invalid
    assert canonicalize('01') == 'ERR'
    assert canonicalize('1.') == 'ERR'
    assert canonicalize('.5') == 'ERR'
    assert canonicalize('+1') == 'ERR'
    assert canonicalize('1e') == 'ERR'
    # trailing comma
    assert canonicalize('[1,]') == 'ERR'
    assert canonicalize('{"a":1,}') == 'ERR'
    # empty
    assert canonicalize('') == 'ERR'
    assert canonicalize('   ') == 'ERR'
    # trailing garbage
    assert canonicalize('1 2') == 'ERR'
    # strings
    assert canonicalize('"a\\u00e9\\n"') == '"a\u00e9\\n"'
    assert canonicalize('"\\/"') == '"/"'
    assert canonicalize('"\\u0000"') == '"\\u0000"'
    assert canonicalize('"\\ud83d\\ude00"') == '"\U0001F600"'
    assert canonicalize('"\\ud83d"') == '"\\ud83d"'
    assert canonicalize('"\\ude00"') == '"\\ude00"'
    assert canonicalize('"\\u001f"') == '"\\u001f"'
    # raw control char
    assert canonicalize('"a\nb"') == 'ERR'
    # unknown escape
    assert canonicalize('"\\x"') == 'ERR'
    # object key ordering (UTF-16)
    assert canonicalize('{"b":1,"a":2}') == '{\n  "a": 2,\n  "b": 1\n}'
    # last key wins
    assert canonicalize('{"a":1,"a":2}') == '{\n  "a": 2\n}'
    # nested
    ex = '{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}'
    expected = '{\n  "a": "x\u00e9\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}'
    assert canonicalize(ex) == expected
    # deep nesting
    assert canonicalize('[[[]]]') == '[\n  [\n    []\n  ]\n]'
    # unicode key order: supplementary vs BMP
    # "\U00010000" utf16 = D800 DC00, "\uFFFF" = FFFF, so FFFF < D800? No: FFFF > D800
    r = canonicalize('{"\U00010000":1,"\uffff":2}')
    # FFFF (0xFFFF) < D800 (0xD800)? 0xFFFF=65535, 0xD800=55296, so D800 < FFFF
    # so U+10000 comes first
    assert r == '{\n  "\U00010000": 1,\n  "\uffff": 2\n}', r
    # whitespace
    assert canonicalize(' \t\r\n[1]\n') == '[\n  1\n]'
    # bad structure
    assert canonicalize('{') == 'ERR'
    assert canonicalize('[1 2]') == 'ERR'
    assert canonicalize('{"a" 1}') == 'ERR'
    assert canonicalize('{"a":}') == 'ERR'
    # literal prefixes
    assert canonicalize('tru') == 'ERR'
    assert canonicalize('truex') == 'ERR'
    # number formats
    assert canonicalize('-1.5e-10') == '-1.5e-10'
    assert canonicalize('0') == '0'
    assert canonicalize('-0.0') == '-0.0'


def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write("ERR\n")
        return
    result = canonicalize(text)
    sys.stdout.write(result + "\n")


if __name__ == "__main__":
    main()
