import sys
import json

def parse_json(s: str):
    """Parse exactly one JSON value (RFC 8259), return (ok, value, number_texts)
    We'll implement a custom parser to preserve number text and handle errors."""
    # We'll use Python's json with a custom number handling? Python's json loses number text.
    # So implement a recursive descent parser returning a structure where numbers keep text.
    # Represent values as tuples: ('num', text), ('str', decoded), ('bool', True/False),
    # ('null', None), ('arr', [items]), ('obj', dict) — dict last wins.
    # We'll implement our own to be strict about RFC 8259.

    n = len(s)
    i = 0

    class P:
        def __init__(self):
            self.i = 0

        def skip_ws(self):
            while self.i < n and s[self.i] in ' \t\r\n':
                self.i += 1

        def parse_value(self):
            self.skip_ws()
            if self.i >= n:
                raise ValueError("empty")
            c = s[self.i]
            if c == '{':
                return self.parse_object()
            elif c == '[':
                return self.parse_array()
            elif c == '"':
                return ('str', self.parse_string())
            elif c == 't':
                if s[self.i:self.i+4] == 'true':
                    self.i += 4
                    return ('bool', True)
                raise ValueError("bad literal")
            elif c == 'f':
                if s[self.i:self.i+5] == 'false':
                    self.i += 5
                    return ('bool', False)
                raise ValueError("bad literal")
            elif c == 'n':
                if s[self.i:self.i+4] == 'null':
                    self.i += 4
                    return ('null', None)
                raise ValueError("bad literal")
            elif c == '-' or c.isdigit():
                return ('num', self.parse_number())
            else:
                raise ValueError("unexpected char")

        def parse_number(self):
            start = self.i
            if self.i < n and s[self.i] == '-':
                self.i += 1
            # int part
            if self.i >= n:
                raise ValueError("bad number")
            if s[self.i] == '0':
                self.i += 1
                if self.i < n and s[self.i].isdigit():
                    raise ValueError("leading zero")
            elif s[self.i].isdigit():
                while self.i < n and s[self.i].isdigit():
                    self.i += 1
            else:
                raise ValueError("bad number")
            # frac
            if self.i < n and s[self.i] == '.':
                self.i += 1
                if self.i >= n or not s[self.i].isdigit():
                    raise ValueError("bad frac")
                while self.i < n and s[self.i].isdigit():
                    self.i += 1
            # exp
            if self.i < n and s[self.i] in 'eE':
                self.i += 1
                if self.i < n and s[self.i] in '+-':
                    self.i += 1
                if self.i >= n or not s[self.i].isdigit():
                    raise ValueError("bad exp")
                while self.i < n and s[self.i].isdigit():
                    self.i += 1
            return s[start:self.i]

        def parse_string(self):
            # s[self.i] == '"'
            self.i += 1
            out = []
            while True:
                if self.i >= n:
                    raise ValueError("unterminated string")
                c = s[self.i]
                if c == '"':
                    self.i += 1
                    return ''.join(out)
                if c == '\\':
                    self.i += 1
                    if self.i >= n:
                        raise ValueError("bad escape")
                    e = s[self.i]
                    if e == '"':
                        out.append('"'); self.i += 1
                    elif e == '\\':
                        out.append('\\'); self.i += 1
                    elif e == '/':
                        out.append('/'); self.i += 1
                    elif e == 'b':
                        out.append('\b'); self.i += 1
                    elif e == 'f':
                        out.append('\f'); self.i += 1
                    elif e == 'n':
                        out.append('\n'); self.i += 1
                    elif e == 'r':
                        out.append('\r'); self.i += 1
                    elif e == 't':
                        out.append('\t'); self.i += 1
                    elif e == 'u':
                        self.i += 1
                        if self.i + 4 > n:
                            raise ValueError("bad unicode escape")
                        hexs = s[self.i:self.i+4]
                        if not all(h in '0123456789abcdefABCDEF' for h in hexs):
                            raise ValueError("bad unicode escape")
                        cp = int(hexs, 16)
                        self.i += 4
                        # surrogate pair handling
                        if 0xD800 <= cp <= 0xDBFF:
                            # high surrogate, need low
                            if self.i + 6 <= n and s[self.i] == '\\' and s[self.i+1] == 'u':
                                hexs2 = s[self.i+2:self.i+6]
                                if all(h in '0123456789abcdefABCDEF' for h in hexs2):
                                    cp2 = int(hexs2, 16)
                                    if 0xDC00 <= cp2 <= 0xDFFF:
                                        self.i += 6
                                        code = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                        out.append(chr(code))
                                        continue
                            # unpaired high surrogate: keep as surrogate char (will be escaped on output)
                            out.append(chr(cp))
                        elif 0xDC00 <= cp <= 0xDFFF:
                            # unpaired low surrogate
                            out.append(chr(cp))
                        else:
                            out.append(chr(cp))
                    else:
                        raise ValueError("unknown escape")
                elif ord(c) < 0x20:
                    raise ValueError("raw control char")
                else:
                    out.append(c)
                    self.i += 1

        def parse_object(self):
            self.i += 1  # '{'
            obj = {}
            self.skip_ws()
            if self.i < n and s[self.i] == '}':
                self.i += 1
                return ('obj', obj)
            while True:
                self.skip_ws()
                if self.i >= n or s[self.i] != '"':
                    raise ValueError("expected key")
                key = self.parse_string()
                self.skip_ws()
                if self.i >= n or s[self.i] != ':':
                    raise ValueError("expected colon")
                self.i += 1
                val = self.parse_value()
                obj[key] = val
                self.skip_ws()
                if self.i >= n:
                    raise ValueError("unterminated object")
                if s[self.i] == ',':
                    self.i += 1
                    continue
                elif s[self.i] == '}':
                    self.i += 1
                    return ('obj', obj)
                else:
                    raise ValueError("expected , or }")

        def parse_array(self):
            self.i += 1  # '['
            arr = []
            self.skip_ws()
            if self.i < n and s[self.i] == ']':
                self.i += 1
                return ('arr', arr)
            while True:
                val = self.parse_value()
                arr.append(val)
                self.skip_ws()
                if self.i >= n:
                    raise ValueError("unterminated array")
                if s[self.i] == ',':
                    self.i += 1
                    continue
                elif s[self.i] == ']':
                    self.i += 1
                    return ('arr', arr)
                else:
                    raise ValueError("expected , or ]")

    p = P()
    try:
        p.skip_ws()
        if p.i >= n:
            return (False, None)
        val = p.parse_value()
        p.skip_ws()
        if p.i != n:
            return (False, None)
        return (True, val)
    except (ValueError, IndexError):
        return (False, None)


def utf16_key(s: str):
    """Sort key comparing UTF-16 code units."""
    return s.encode('utf-16-be', 'surrogatepass')


def escape_string(s: str) -> str:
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


def render(val, indent=0):
    kind = val[0]
    if kind == 'obj':
        obj = val[1]
        if not obj:
            return '{}'
        lines = ['{']
        keys = sorted(obj.keys(), key=utf16_key)
        for idx, k in enumerate(keys):
            v = obj[k]
            line = '  ' * (indent + 1) + escape_string(k) + ': ' + render(v, indent + 1)
            if idx != len(keys) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + '}')
        return '\n'.join(lines)
    elif kind == 'arr':
        arr = val[1]
        if not arr:
            return '[]'
        lines = ['[']
        for idx, v in enumerate(arr):
            line = '  ' * (indent + 1) + render(v, indent + 1)
            if idx != len(arr) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + ']')
        return '\n'.join(lines)
    elif kind == 'num':
        return val[1]
    elif kind == 'str':
        return escape_string(val[1])
    elif kind == 'bool':
        return 'true' if val[1] else 'false'
    elif kind == 'null':
        return 'null'
    else:
        raise ValueError("bad value")


def canonicalize(text: str) -> str:
    ok, val = parse_json(text)
    if not ok:
        return 'ERR'
    return render(val) + '\n'


def selftest():
    # Rule: numbers print exactly as input
    assert canonicalize('1.50') == '1.50\n'
    assert canonicalize('-0') == '-0\n'
    assert canonicalize('1e5') == '1e5\n'
    assert canonicalize('1E+5') == '1E+5\n'
    # Rule: leading zeros invalid
    assert canonicalize('01') == 'ERR'
    assert canonicalize('-01') == 'ERR'
    # Rule: trailing dot / leading dot invalid
    assert canonicalize('1.') == 'ERR'
    assert canonicalize('.5') == 'ERR'
    # Rule: trailing commas invalid
    assert canonicalize('[1,]') == 'ERR'
    assert canonicalize('{"a":1,}') == 'ERR'
    # Rule: empty input invalid
    assert canonicalize('') == 'ERR'
    assert canonicalize('   ') == 'ERR'
    # Rule: trailing garbage invalid
    assert canonicalize('1 2') == 'ERR'
    assert canonicalize('{}x') == 'ERR'
    # Rule: unknown escapes invalid
    assert canonicalize('"\\x"') == 'ERR'
    # Rule: raw control chars invalid
    assert canonicalize('"a\nb"') == 'ERR'
    # Rule: repeated keys last wins
    assert canonicalize('{"a":1,"a":2}') == '{\n  "a": 2\n}\n'
    # Rule: object keys sorted by UTF-16 code units
    # 'a' (0x61) < 'b' (0x62); also test astral vs BMP: U+FFFD (0xFFFD) vs U+10000 (surrogate pair D800 DC00)
    # UTF-16: U+FFFD = FFFD; U+10000 = D800 DC00, so D800 < FFFD, so U+10000 sorts before U+FFFD
    s = '{"\\ufffd":1,"\\ud800\\udc00":2}'
    out = canonicalize(s)
    # Expect the astral char first
    assert out.startswith('{\n  "\U00010000": 2,\n  "\ufffd": 1\n}\n'), repr(out)
    # Rule: string escapes
    assert canonicalize('"\\u00e9"') == '"é"\n'
    assert canonicalize('"/"') == '"/"\n'
    assert canonicalize('"\\/"') == '"/"\n'
    assert canonicalize('"\\n\\t\\r"') == '"\\n\\t\\r"\n'
    assert canonicalize('"\\u0001"') == '"\\u0001"\n'
    # unpaired surrogate escaped
    assert canonicalize('"\\ud800"') == '"\\ud800"\n'
    assert canonicalize('"\\udc00"') == '"\\udc00"\n'
    # surrogate pair decoded
    assert canonicalize('"\\ud83d\\ude00"') == '"\U0001F600"\n'
    # Rule: empty containers
    assert canonicalize('{}') == '{}\n'
    assert canonicalize('[]') == '[]\n'
    # Example from task
    inp = '{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}'
    exp = '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}\n'
    assert canonicalize(inp) == exp, repr(canonicalize(inp))
    # booleans/null
    assert canonicalize('true') == 'true\n'
    assert canonicalize('false') == 'false\n'
    assert canonicalize('null') == 'null\n'
    # whitespace surrounding
    assert canonicalize(' \t\r\n1 \t\r\n') == '1\n'
    # nested indent
    assert canonicalize('[[]]') == '[\n  []\n]\n'
    # key escaping
    assert canonicalize('{"a\\"b":1}') == '{\n  "a\\"b": 1\n}\n'
    # negative numbers
    assert canonicalize('-1') == '-1\n'
    assert canonicalize('-0.0') == '-0.0\n'


if __name__ == "__main__":
    data = sys.stdin.buffer.read().decode('utf-8', errors='replace')
    sys.stdout.write(canonicalize(data))
