import sys
import json
import re

def parse_json(s):
    """Parse a JSON document exactly per RFC 8259, returning (ok, value) where value
    preserves number text via a wrapper class."""
    class Num:
        __slots__ = ('text',)
        def __init__(self, text):
            self.text = text
    class Arr:
        __slots__ = ('items',)
        def __init__(self, items):
            self.items = items
    class Obj:
        __slots__ = ('pairs',)
        def __init__(self, pairs):
            self.pairs = pairs

    n = len(s)
    i = 0

    def skip_ws():
        nonlocal i
        while i < n and s[i] in ' \t\r\n':
            i += 1

    def parse_value():
        nonlocal i
        skip_ws()
        if i >= n:
            raise ValueError("eof")
        c = s[i]
        if c == '{':
            return parse_object()
        elif c == '[':
            return parse_array()
        elif c == '"':
            return parse_string()
        elif c == 't':
            if s[i:i+4] == 'true':
                i += 4
                return ('lit', 'true')
            raise ValueError("bad literal")
        elif c == 'f':
            if s[i:i+5] == 'false':
                i += 5
                return ('lit', 'false')
            raise ValueError("bad literal")
        elif c == 'n':
            if s[i:i+4] == 'null':
                i += 4
                return ('lit', 'null')
            raise ValueError("bad literal")
        elif c == '-' or c.isdigit():
            return parse_number()
        else:
            raise ValueError("unexpected char")

    num_re = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?')

    def parse_number():
        nonlocal i
        m = num_re.match(s, i)
        if not m:
            raise ValueError("bad number")
        text = m.group(0)
        i = m.end()
        return ('num', Num(text))

    def parse_string():
        nonlocal i
        # s[i] == '"'
        i += 1
        out = []
        while True:
            if i >= n:
                raise ValueError("unterminated string")
            c = s[i]
            if c == '"':
                i += 1
                return ('str', ''.join(out))
            elif c == '\\':
                i += 1
                if i >= n:
                    raise ValueError("bad escape")
                e = s[i]
                if e == '"':
                    out.append('"'); i += 1
                elif e == '\\':
                    out.append('\\'); i += 1
                elif e == '/':
                    out.append('/'); i += 1
                elif e == 'b':
                    out.append('\b'); i += 1
                elif e == 'f':
                    out.append('\f'); i += 1
                elif e == 'n':
                    out.append('\n'); i += 1
                elif e == 'r':
                    out.append('\r'); i += 1
                elif e == 't':
                    out.append('\t'); i += 1
                elif e == 'u':
                    i += 1
                    if i + 4 > n:
                        raise ValueError("bad unicode escape")
                    hx = s[i:i+4]
                    if not re.fullmatch(r'[0-9a-fA-F]{4}', hx):
                        raise ValueError("bad unicode escape")
                    cp = int(hx, 16)
                    i += 4
                    if 0xD800 <= cp <= 0xDBFF:
                        # high surrogate; try to pair
                        if i + 6 <= n and s[i] == '\\' and s[i+1] == 'u':
                            hx2 = s[i+2:i+6]
                            if re.fullmatch(r'[0-9a-fA-F]{4}', hx2):
                                cp2 = int(hx2, 16)
                                if 0xDC00 <= cp2 <= 0xDFFF:
                                    combined = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                    out.append(chr(combined))
                                    i += 6
                                    continue
                        # unpaired high surrogate
                        out.append(chr(cp))
                    elif 0xDC00 <= cp <= 0xDFFF:
                        out.append(chr(cp))
                    else:
                        out.append(chr(cp))
                else:
                    raise ValueError("unknown escape")
            elif ord(c) < 0x20:
                raise ValueError("raw control char")
            else:
                out.append(c)
                i += 1

    def parse_array():
        nonlocal i
        i += 1  # '['
        items = []
        skip_ws()
        if i < n and s[i] == ']':
            i += 1
            return ('arr', Arr(items))
        while True:
            val = parse_value()
            items.append(val)
            skip_ws()
            if i >= n:
                raise ValueError("eof in array")
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == ']':
                i += 1
                return ('arr', Arr(items))
            else:
                raise ValueError("bad array")

    def parse_object():
        nonlocal i
        i += 1  # '{'
        pairs = []
        skip_ws()
        if i < n and s[i] == '}':
            i += 1
            return ('obj', Obj(pairs))
        while True:
            skip_ws()
            if i >= n or s[i] != '"':
                raise ValueError("expected key")
            k = parse_string()[1]
            skip_ws()
            if i >= n or s[i] != ':':
                raise ValueError("expected colon")
            i += 1
            v = parse_value()
            pairs.append((k, v))
            skip_ws()
            if i >= n:
                raise ValueError("eof in object")
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == '}':
                i += 1
                return ('obj', Obj(pairs))
            else:
                raise ValueError("bad object")

    skip_ws()
    if i >= n:
        return False, None
    try:
        val = parse_value()
    except ValueError:
        return False, None
    skip_ws()
    if i != n:
        return False, None
    return True, val


def utf16_key(s):
    """Sort key comparing UTF-16 code units."""
    result = []
    for ch in s:
        cp = ord(ch)
        if cp > 0xFFFF:
            cp -= 0x10000
            hi = 0xD800 + (cp >> 10)
            lo = 0xDC00 + (cp & 0x3FF)
            result.append(hi)
            result.append(lo)
        else:
            result.append(cp)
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
    kind, v = val
    if kind == 'lit':
        return v
    if kind == 'num':
        return v.text
    if kind == 'str':
        return encode_string(v)
    pad = '  ' * (indent + 1)
    endpad = '  ' * indent
    if kind == 'arr':
        if not v.items:
            return '[]'
        lines = ['[']
        parts = []
        for item in v.items:
            parts.append(pad + render(item, indent + 1))
        lines.append(',\n'.join(parts))
        lines.append(endpad + ']')
        return '\n'.join(lines)
    if kind == 'obj':
        if not v.pairs:
            return '{}'
        # last value wins; sort by UTF-16 code units of key
        d = {}
        for k, vv in v.pairs:
            d[k] = vv
        keys = sorted(d.keys(), key=utf16_key)
        lines = ['{']
        parts = []
        for k in keys:
            parts.append(pad + encode_string(k) + ': ' + render(d[k], indent + 1))
        lines.append(',\n'.join(parts))
        lines.append(endpad + '}')
        return '\n'.join(lines)
    raise AssertionError("bad kind")


def process(text):
    ok, val = parse_json(text)
    if not ok:
        return "ERR\n"
    return render(val, 0) + "\n"


def selftest():
    # Basic example
    inp = '{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}'
    exp = '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}\n'
    assert process(inp) == exp

    # Trailing comma invalid
    assert process('[1,]') == "ERR\n"
    assert process('{"a":1,}') == "ERR\n"

    # Leading zero invalid
    assert process('01') == "ERR\n"
    assert process('1.') == "ERR\n"
    assert process('.5') == "ERR\n"

    # Unknown escape
    assert process('"\\x"') == "ERR\n"

    # Raw control char in string
    assert process('"a\x01b"') == "ERR\n"

    # Trailing garbage
    assert process('1 2') == "ERR\n"
    assert process('truex') == "ERR\n"

    # Empty input
    assert process('') == "ERR\n"
    assert process('   ') == "ERR\n"

    # Numbers preserved
    assert process('1.50') == "1.50\n"
    assert process('1e5') == "1e5\n"
    assert process('-0') == "-0\n"

    # Literals
    assert process('true') == "true\n"
    assert process('false') == "false\n"
    assert process('null') == "null\n"

    # Empty containers
    assert process('{}') == "{}\n"
    assert process('[]') == "[]\n"

    # Duplicate keys: last wins
    assert process('{"a":1,"a":2}') == '{\n  "a": 2\n}\n'

    # Key sorting by UTF-16 code units
    # '\uFFFF' vs surrogate pair: '\uFFFF' (0xFFFF) > high surrogate 0xD800
    # so emoji (surrogate pair starting 0xD8xx) should sort before \uFFFF
    inp = '{"\\uFFFF": 1, "\\uD83D\\uDE00": 2}'
    out = process(inp)
    # emoji key sorts first
    assert out == '{\n  "😀": 2,\n  "\\uffff": 1\n}\n'

    # Escape re-encoding
    assert process('"a\\/b"') == '"a/b"\n'
    assert process('"\\u0001"') == '"\\u0001"\n'
    assert process('"\\uD800"') == '"\\uD800"\n'  # unpaired surrogate
    assert process('"\\uD83D\\uDE00"') == '"😀"\n'  # surrogate pair

    # Nested indentation
    assert process('[[1]]') == '[\n  [\n    1\n  ]\n]\n'

    # Whitespace allowed around
    assert process('  \t\r\n 1 \n') == "1\n"

    # Invalid: trailing whitespace-then-garbage
    assert process('1 x') == "ERR\n"


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(process(data))
