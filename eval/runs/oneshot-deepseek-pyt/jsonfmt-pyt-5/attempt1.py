import sys
import json as _json

# ---------------- JSON Parser (strict, preserves number text) ----------------

class ParseError(Exception):
    pass

class Num:
    __slots__ = ("text",)
    def __init__(self, text):
        self.text = text

class JStr:
    __slots__ = ("value",)
    def __init__(self, value):
        self.value = value

class JObj:
    __slots__ = ("members",)  # list of (key, value)
    def __init__(self, members):
        self.members = members

class JArr:
    __slots__ = ("items",)
    def __init__(self, items):
        self.items = items

class JBool:
    __slots__ = ("value",)
    def __init__(self, value):
        self.value = value

class JNull:
    __slots__ = ()
    def __init__(self):
        pass

class Parser:
    def __init__(self, s):
        self.s = s
        self.n = len(s)
        self.i = 0

    def peek(self):
        if self.i < self.n:
            return self.s[self.i]
        return ''

    def skip_ws(self):
        s = self.s
        n = self.n
        i = self.i
        while i < n:
            c = s[i]
            if c == ' ' or c == '\t' or c == '\n' or c == '\r':
                i += 1
            else:
                break
        self.i = i

    def parse_value(self):
        self.skip_ws()
        if self.i >= self.n:
            raise ParseError()
        c = self.s[self.i]
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == 't':
            self.expect_literal("true")
            return JBool(True)
        if c == 'f':
            self.expect_literal("false")
            return JBool(False)
        if c == 'n':
            self.expect_literal("null")
            return JNull()
        if c == '-' or ('0' <= c <= '9'):
            return self.parse_number()
        raise ParseError()

    def expect_literal(self, lit):
        if self.s[self.i:self.i+len(lit)] != lit:
            raise ParseError()
        self.i += len(lit)

    def parse_number(self):
        s = self.s
        n = self.n
        start = self.i
        i = self.i
        if i < n and s[i] == '-':
            i += 1
        if i >= n:
            raise ParseError()
        if s[i] == '0':
            i += 1
        elif '1' <= s[i] <= '9':
            i += 1
            while i < n and '0' <= s[i] <= '9':
                i += 1
        else:
            raise ParseError()
        if i < n and s[i] == '.':
            i += 1
            if i >= n or not ('0' <= s[i] <= '9'):
                raise ParseError()
            while i < n and '0' <= s[i] <= '9':
                i += 1
        if i < n and (s[i] == 'e' or s[i] == 'E'):
            i += 1
            if i < n and (s[i] == '+' or s[i] == '-'):
                i += 1
            if i >= n or not ('0' <= s[i] <= '9'):
                raise ParseError()
            while i < n and '0' <= s[i] <= '9':
                i += 1
        self.i = i
        return Num(s[start:i])

    def parse_string(self):
        # assumes current char is '"'
        s = self.s
        n = self.n
        i = self.i + 1
        out = []
        while True:
            if i >= n:
                raise ParseError()
            c = s[i]
            if c == '"':
                i += 1
                break
            if c == '\\':
                i += 1
                if i >= n:
                    raise ParseError()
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
                        raise ParseError()
                    hexs = s[i:i+4]
                    for h in hexs:
                        if not (('0' <= h <= '9') or ('a' <= h <= 'f') or ('A' <= h <= 'F')):
                            raise ParseError()
                    cp = int(hexs, 16)
                    i += 4
                    if 0xD800 <= cp <= 0xDBFF:
                        # high surrogate, try to pair
                        if i + 1 < n and s[i] == '\\' and s[i+1] == 'u':
                            if i + 6 <= n:
                                hexs2 = s[i+2:i+6]
                                ok = True
                                for h in hexs2:
                                    if not (('0' <= h <= '9') or ('a' <= h <= 'f') or ('A' <= h <= 'F')):
                                        ok = False
                                        break
                                if ok:
                                    cp2 = int(hexs2, 16)
                                    if 0xDC00 <= cp2 <= 0xDFFF:
                                        out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)))
                                        i += 6
                                        continue
                        # unpaired high surrogate -> keep as surrogate marker
                        out.append(chr(cp))
                    elif 0xDC00 <= cp <= 0xDFFF:
                        out.append(chr(cp))
                    else:
                        out.append(chr(cp))
                else:
                    raise ParseError()
            elif ord(c) < 0x20:
                raise ParseError()
            else:
                out.append(c)
                i += 1
        self.i = i
        return JStr(''.join(out))

    def parse_object(self):
        # current char '{'
        self.i += 1
        self.skip_ws()
        members = []
        if self.i < self.n and self.s[self.i] == '}':
            self.i += 1
            return JObj(members)
        while True:
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != '"':
                raise ParseError()
            key = self.parse_string()
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ':':
                raise ParseError()
            self.i += 1
            val = self.parse_value()
            members.append((key.value, val))
            self.skip_ws()
            if self.i >= self.n:
                raise ParseError()
            c = self.s[self.i]
            if c == ',':
                self.i += 1
                continue
            elif c == '}':
                self.i += 1
                return JObj(members)
            else:
                raise ParseError()

    def parse_array(self):
        self.i += 1
        self.skip_ws()
        items = []
        if self.i < self.n and self.s[self.i] == ']':
            self.i += 1
            return JArr(items)
        while True:
            items.append(self.parse_value())
            self.skip_ws()
            if self.i >= self.n:
                raise ParseError()
            c = self.s[self.i]
            if c == ',':
                self.i += 1
                continue
            elif c == ']':
                self.i += 1
                return JArr(items)
            else:
                raise ParseError()

    def parse_document(self):
        self.skip_ws()
        if self.i >= self.n:
            raise ParseError()
        val = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            raise ParseError()
        return val


def parse_json(text):
    return Parser(text).parse_document()


# ---------------- Serializer ----------------

def utf16_key(key):
    # Return tuple of UTF-16 code units for comparison.
    units = []
    for ch in key:
        cp = ord(ch)
        if cp <= 0xFFFF:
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


def serialize(val, indent=0):
    ind = '  ' * indent
    ind_inner = '  ' * (indent + 1)
    if isinstance(val, JNull):
        return 'null'
    if isinstance(val, JBool):
        return 'true' if val.value else 'false'
    if isinstance(val, Num):
        return val.text
    if isinstance(val, JStr):
        return encode_string(val.value)
    if isinstance(val, JArr):
        if not val.items:
            return '[]'
        lines = []
        for item in val.items:
            lines.append(ind_inner + serialize(item, indent + 1))
        return '[\n' + ',\n'.join(lines) + '\n' + ind + ']'
    if isinstance(val, JObj):
        # last key wins
        d = {}
        for k, v in val.members:
            d[k] = v
        if not d:
            return '{}'
        keys = sorted(d.keys(), key=utf16_key)
        lines = []
        for k in keys:
            lines.append(ind_inner + encode_string(k) + ': ' + serialize(d[k], indent + 1))
        return '{\n' + ',\n'.join(lines) + '\n' + ind + '}'
    raise TypeError()


def canonical(text):
    try:
        val = parse_json(text)
    except ParseError:
        return 'ERR'
    except Exception:
        return 'ERR'
    try:
        return serialize(val) + '\n'
    except Exception:
        return 'ERR'


# ---------------- Selftest ----------------

def selftest():
    # Basic example
    inp = '{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}'
    exp = '{\n  "a": "x\u00e9\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}\n'
    assert canonical(inp) == exp

    # Trailing comma invalid
    assert canonical('[1,]') == 'ERR'
    assert canonical('{"a":1,}') == 'ERR'

    # Leading zero invalid
    assert canonical('01') == 'ERR'
    assert canonical('1.') == 'ERR'
    assert canonical('.5') == 'ERR'

    # Trailing garbage
    assert canonical('1 2') == 'ERR'
    assert canonical('') == 'ERR'
    assert canonical('   ') == 'ERR'

    # Unknown escape
    assert canonical('"\\x"') == 'ERR'

    # Raw control char in string
    assert canonical('"a\x01b"') == 'ERR'

    # Number text preserved
    assert canonical('1.50') == '1.50\n'
    assert canonical('1e5') == '1e5\n'
    assert canonical('-0') == '-0\n'
    assert canonical('1E+3') == '1E+3\n'

    # Last key wins
    assert canonical('{"a":1,"a":2}') == '{\n  "a": 2\n}\n'

    # Key sorting by UTF-16 code units
    # "\u00e9" (0x00e9) vs "\uffff" (0xffff) vs surrogate pair char U+10000 (0xD800,0xDC00)
    inp = '{"\\uffff":1,"\\u00e9":2,"\\ud800\\udc00":3}'
    out = canonical(inp)
    # order: 0x00e9, 0xD800..., 0xffff
    assert out == '{\n  "\u00e9": 2,\n  "\U00010000": 3,\n  "\uffff": 1\n}\n'

    # Escapes re-encoded
    assert canonical('"a\\/b"') == '"a/b"\n'
    assert canonical('"\\u0001"') == '"\\u0001"\n'
    assert canonical('"\\ud800"') == '"\\ud800"\n'  # unpaired surrogate
    assert canonical('"\\ud83d\\ude00"') == '"\U0001f600"\n'
    assert canonical('"\\b\\f"') == '"\\u0008\\u000c"\n'

    # Empty containers
    assert canonical('{}') == '{}\n'
    assert canonical('[]') == '[]\n'

    # Whitespace tolerance
    assert canonical(' \t\r\n[1]\n') == '[\n  1\n]\n'

    # Nested indentation
    assert canonical('[[1]]') == '[\n  [\n    1\n  ]\n]\n'

    # Literals
    assert canonical('true') == 'true\n'
    assert canonical('false') == 'false\n'
    assert canonical('null') == 'null\n'

    # Invalid literals
    assert canonical('True') == 'ERR'
    assert canonical('nul') == 'ERR'
    assert canonical('truex') == 'ERR'

    # Object without colon
    assert canonical('{"a" 1}') == 'ERR'

    # Non-string key
    assert canonical('{1:2}') == 'ERR'

    # Bad unicode escape
    assert canonical('"\\u00g0"') == 'ERR'
    assert canonical('"\\u00"') == 'ERR'

    # Minus alone
    assert canonical('-') == 'ERR'
    assert canonical('1e') == 'ERR'
    assert canonical('1e+') == 'ERR'

    # Control char in key
    assert canonical('{"\x01":1}') == 'ERR'


# ---------------- Main ----------------

if __name__ == "__main__":
    data = sys.stdin.buffer.read().decode('utf-8')
    sys.stdout.write(canonical(data))
