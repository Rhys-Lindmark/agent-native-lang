import sys
import json


def _utf16_key(s):
    # Return tuple of UTF-16 code units for comparison
    result = []
    for ch in s:
        cp = ord(ch)
        if cp > 0xFFFF:
            cp -= 0x10000
            result.append(0xD800 + (cp >> 10))
            result.append(0xDC00 + (cp & 0x3FF))
        else:
            result.append(cp)
    return tuple(result)


class _Num:
    __slots__ = ("text",)
    def __init__(self, text):
        self.text = text


class _Str:
    __slots__ = ("value",)
    def __init__(self, value):
        self.value = value


class _Bool:
    __slots__ = ("value",)
    def __init__(self, value):
        self.value = value


class _Null:
    pass


_NULL = _Null()


class _ParseError(Exception):
    pass


class _Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.n = len(s)

    def skip_ws(self):
        s = self.s
        n = self.n
        i = self.i
        while i < n and s[i] in " \t\r\n":
            i += 1
        self.i = i

    def parse(self):
        self.skip_ws()
        if self.i >= self.n:
            raise _ParseError()
        val = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            raise _ParseError()
        return val

    def parse_value(self):
        if self.i >= self.n:
            raise _ParseError()
        c = self.s[self.i]
        if c == "{":
            return self.parse_object()
        elif c == "[":
            return self.parse_array()
        elif c == '"':
            return _Str(self.parse_string())
        elif c == "t":
            return self.parse_literal("true", _Bool(True))
        elif c == "f":
            return self.parse_literal("false", _Bool(False))
        elif c == "n":
            return self.parse_literal("null", _NULL)
        elif c == "-" or ("0" <= c <= "9"):
            return self.parse_number()
        else:
            raise _ParseError()

    def parse_literal(self, lit, val):
        if self.s[self.i:self.i + len(lit)] != lit:
            raise _ParseError()
        self.i += len(lit)
        return val

    def parse_object(self):
        # assumes s[i] == '{'
        self.i += 1
        self.skip_ws()
        members = {}
        if self.i < self.n and self.s[self.i] == "}":
            self.i += 1
            return _Obj(members)
        while True:
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != '"':
                raise _ParseError()
            key = self.parse_string()
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ":":
                raise _ParseError()
            self.i += 1
            self.skip_ws()
            val = self.parse_value()
            members[key] = val
            self.skip_ws()
            if self.i >= self.n:
                raise _ParseError()
            c = self.s[self.i]
            if c == ",":
                self.i += 1
                continue
            elif c == "}":
                self.i += 1
                return _Obj(members)
            else:
                raise _ParseError()

    def parse_array(self):
        self.i += 1
        self.skip_ws()
        items = []
        if self.i < self.n and self.s[self.i] == "]":
            self.i += 1
            return _Arr(items)
        while True:
            self.skip_ws()
            val = self.parse_value()
            items.append(val)
            self.skip_ws()
            if self.i >= self.n:
                raise _ParseError()
            c = self.s[self.i]
            if c == ",":
                self.i += 1
                continue
            elif c == "]":
                self.i += 1
                return _Arr(items)
            else:
                raise _ParseError()

    def parse_number(self):
        s = self.s
        n = self.n
        start = self.i
        i = self.i
        if i < n and s[i] == "-":
            i += 1
        if i >= n:
            raise _ParseError()
        if s[i] == "0":
            i += 1
        elif "1" <= s[i] <= "9":
            i += 1
            while i < n and "0" <= s[i] <= "9":
                i += 1
        else:
            raise _ParseError()
        if i < n and s[i] == ".":
            i += 1
            if i >= n or not ("0" <= s[i] <= "9"):
                raise _ParseError()
            while i < n and "0" <= s[i] <= "9":
                i += 1
        if i < n and s[i] in "eE":
            i += 1
            if i < n and s[i] in "+-":
                i += 1
            if i >= n or not ("0" <= s[i] <= "9"):
                raise _ParseError()
            while i < n and "0" <= s[i] <= "9":
                i += 1
        self.i = i
        return _Num(s[start:i])

    def parse_string(self):
        s = self.s
        n = self.n
        i = self.i
        # s[i] == '"'
        i += 1
        out = []
        while True:
            if i >= n:
                raise _ParseError()
            c = s[i]
            if c == '"':
                i += 1
                self.i = i
                return "".join(out)
            elif c == "\\":
                i += 1
                if i >= n:
                    raise _ParseError()
                e = s[i]
                if e == '"':
                    out.append('"')
                    i += 1
                elif e == "\\":
                    out.append("\\")
                    i += 1
                elif e == "/":
                    out.append("/")
                    i += 1
                elif e == "b":
                    out.append("\b")
                    i += 1
                elif e == "f":
                    out.append("\f")
                    i += 1
                elif e == "n":
                    out.append("\n")
                    i += 1
                elif e == "r":
                    out.append("\r")
                    i += 1
                elif e == "t":
                    out.append("\t")
                    i += 1
                elif e == "u":
                    i += 1
                    if i + 4 > n:
                        raise _ParseError()
                    hexs = s[i:i + 4]
                    for h in hexs:
                        if h not in "0123456789abcdefABCDEF":
                            raise _ParseError()
                    code = int(hexs, 16)
                    i += 4
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate; must be followed by \uXXXX low surrogate
                        if i + 6 <= n and s[i] == "\\" and s[i + 1] == "u":
                            hexs2 = s[i + 2:i + 6]
                            ok = True
                            for h in hexs2:
                                if h not in "0123456789abcdefABCDEF":
                                    ok = False
                                    break
                            if ok:
                                code2 = int(hexs2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    cp = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    out.append(chr(cp))
                                    i += 6
                                    continue
                        # unpaired high surrogate
                        out.append(chr(code))
                    elif 0xDC00 <= code <= 0xDFFF:
                        # unpaired low surrogate
                        out.append(chr(code))
                    else:
                        out.append(chr(code))
                else:
                    raise _ParseError()
            elif ord(c) < 0x20:
                raise _ParseError()
            else:
                out.append(c)
                i += 1


class _Obj:
    __slots__ = ("members",)
    def __init__(self, members):
        self.members = members


class _Arr:
    __slots__ = ("items",)
    def __init__(self, items):
        self.items = items


_ESCAPE_MAP = {
    '"': '\\"',
    "\\": "\\\\",
    "\n": "\\n",
    "\t": "\\t",
    "\r": "\\r",
}


def _encode_string(s):
    out = ['"']
    for ch in s:
        cp = ord(ch)
        if ch in _ESCAPE_MAP:
            out.append(_ESCAPE_MAP[ch])
        elif cp < 0x20:
            out.append("\\u%04x" % cp)
        elif 0xD800 <= cp <= 0xDFFF:
            out.append("\\u%04x" % cp)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _format(val, level, out):
    indent = "  " * level
    if isinstance(val, _Obj):
        if not val.members:
            out.append("{}")
            return
        out.append("{\n")
        keys = sorted(val.members.keys(), key=_utf16_key)
        inner_indent = "  " * (level + 1)
        for idx, k in enumerate(keys):
            out.append(inner_indent)
            out.append(_encode_string(k))
            out.append(": ")
            _format(val.members[k], level + 1, out)
            if idx != len(keys) - 1:
                out.append(",\n")
            else:
                out.append("\n")
        out.append(indent)
        out.append("}")
    elif isinstance(val, _Arr):
        if not val.items:
            out.append("[]")
            return
        out.append("[\n")
        inner_indent = "  " * (level + 1)
        for idx, item in enumerate(val.items):
            out.append(inner_indent)
            _format(item, level + 1, out)
            if idx != len(val.items) - 1:
                out.append(",\n")
            else:
                out.append("\n")
        out.append(indent)
        out.append("]")
    elif isinstance(val, _Str):
        out.append(_encode_string(val.value))
    elif isinstance(val, _Num):
        out.append(val.text)
    elif isinstance(val, _Bool):
        out.append("true" if val.value else "false")
    elif isinstance(val, _Null):
        out.append("null")
    else:
        raise AssertionError("unknown value type")


def canonicalize(text):
    try:
        val = _Parser(text).parse()
    except _ParseError:
        return "ERR\n"
    out = []
    _format(val, 0, out)
    out.append("\n")
    return "".join(out)


def selftest():
    # Basic example
    r = canonicalize('{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}')
    assert r == '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}\n', repr(r)
    # Trailing comma
    assert canonicalize("[1,]") == "ERR\n"
    # Leading zero
    assert canonicalize("01") == "ERR\n"
    # Trailing dot
    assert canonicalize("1.") == "ERR\n"
    # Leading dot
    assert canonicalize(".5") == "ERR\n"
    # Empty input
    assert canonicalize("") == "ERR\n"
    # Whitespace only
    assert canonicalize("   \t\r\n") == "ERR\n"
    # Trailing garbage
    assert canonicalize("1 2") == "ERR\n"
    # Number text preserved
    assert canonicalize("1.50") == "1.50\n"
    assert canonicalize("1e5") == "1e5\n"
    assert canonicalize("-0") == "-0\n"
    # True/false/null
    assert canonicalize("true") == "true\n"
    assert canonicalize("false") == "false\n"
    assert canonicalize("null") == "null\n"
    # Empty containers
    assert canonicalize("{}") == "{}\n"
    assert canonicalize("[]") == "[]\n"
    # Duplicate keys: last wins
    assert canonicalize('{"a":1,"a":2}') == '{\n  "a": 2\n}\n'
    # Key sorting by UTF-16 code units
    # U+10000 (surrogate pair D800 DC00) vs U+E000 (BMP) -> U+E000 < U+10000 in UTF-16
    r = canonicalize('{"\\ud800\\udc00": 1, "\\ue000": 2}')
    assert r == '{\n  "\ue000": 2,\n  "\U00010000": 1\n}\n', repr(r)
    # Escape re-encoding
    assert canonicalize('"\\/\\"\\\\"') == '"/\\"\\\\"\n'
    # Control chars
    assert canonicalize('"\\u0001"') == '"\\u0001"\n'
    assert canonicalize('"\\u001f"') == '"\\u001f"\n'
    # Unpaired surrogate
    assert canonicalize('"\\ud800"') == '"\\ud800"\n'
    assert canonicalize('"\\udc00"') == '"\\udc00"\n'
    # Raw control char in string invalid
    assert canonicalize('"\x01"') == "ERR\n"
    # Unknown escape
    assert canonicalize('"\\x"') == "ERR\n"
    # Nested indentation
    r = canonicalize('{"a":{"b":[1]}}')
    assert r == '{\n  "a": {\n    "b": [\n      1\n    ]\n  }\n}\n', repr(r)
    # Whitespace around
    assert canonicalize('  \t\r\n[1]\n ') == "[\n  1\n]\n"
    # Non-ASCII printed as-is
    assert canonicalize('"é"') == '"é"\n'
    # Surrogate pair decoded
    assert canonicalize('"\\ud83d\\ude00"') == '"\U0001F600"\n'


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(canonicalize(data))
