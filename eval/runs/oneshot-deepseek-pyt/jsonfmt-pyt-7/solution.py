import sys
import json
import re

# ---------- Parser ----------

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.n = len(s)

    def peek(self):
        if self.i < self.n:
            return self.s[self.i]
        return None

    def skip_ws(self):
        while self.i < self.n and self.s[self.i] in ' \t\r\n':
            self.i += 1

    def parse(self):
        self.skip_ws()
        val = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            raise ParseError()
        return val

    def parse_value(self):
        c = self.peek()
        if c is None:
            raise ParseError()
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == '"':
            return ('str', self.parse_string())
        if c == 't':
            self.expect('true')
            return ('lit', 'true')
        if c == 'f':
            self.expect('false')
            return ('lit', 'false')
        if c == 'n':
            self.expect('null')
            return ('lit', 'null')
        if c == '-' or c.isdigit():
            return ('num', self.parse_number())
        raise ParseError()

    def expect(self, word):
        if self.s[self.i:self.i+len(word)] != word:
            raise ParseError()
        self.i += len(word)

    def parse_object(self):
        self.i += 1  # {
        self.skip_ws()
        members = {}
        order = []
        if self.peek() == '}':
            self.i += 1
            return ('obj', members)
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise ParseError()
            key = self.parse_string()
            self.skip_ws()
            if self.peek() != ':':
                raise ParseError()
            self.i += 1
            self.skip_ws()
            val = self.parse_value()
            if key not in members:
                order.append(key)
            members[key] = val
            self.skip_ws()
            c = self.peek()
            if c == ',':
                self.i += 1
                self.skip_ws()
                if self.peek() == '}':
                    raise ParseError()
                continue
            elif c == '}':
                self.i += 1
                return ('obj', members)
            else:
                raise ParseError()

    def parse_array(self):
        self.i += 1  # [
        self.skip_ws()
        elems = []
        if self.peek() == ']':
            self.i += 1
            return ('arr', elems)
        while True:
            self.skip_ws()
            elems.append(self.parse_value())
            self.skip_ws()
            c = self.peek()
            if c == ',':
                self.i += 1
                self.skip_ws()
                if self.peek() == ']':
                    raise ParseError()
                continue
            elif c == ']':
                self.i += 1
                return ('arr', elems)
            else:
                raise ParseError()

    def parse_string(self):
        # assumes current char is '"'
        self.i += 1
        out = []
        while True:
            if self.i >= self.n:
                raise ParseError()
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                return ''.join(out)
            if c == '\\':
                self.i += 1
                if self.i >= self.n:
                    raise ParseError()
                e = self.s[self.i]
                self.i += 1
                if e == '"':
                    out.append('"')
                elif e == '\\':
                    out.append('\\')
                elif e == '/':
                    out.append('/')
                elif e == 'b':
                    out.append('\b')
                elif e == 'f':
                    out.append('\f')
                elif e == 'n':
                    out.append('\n')
                elif e == 'r':
                    out.append('\r')
                elif e == 't':
                    out.append('\t')
                elif e == 'u':
                    if self.i + 4 > self.n:
                        raise ParseError()
                    hexs = self.s[self.i:self.i+4]
                    if not re.fullmatch(r'[0-9a-fA-F]{4}', hexs):
                        raise ParseError()
                    cp = int(hexs, 16)
                    self.i += 4
                    if 0xD800 <= cp <= 0xDBFF:
                        # high surrogate, need low
                        if self.i + 2 <= self.n and self.s[self.i] == '\\' and self.s[self.i+1] == 'u':
                            if self.i + 6 > self.n:
                                raise ParseError()
                            hexs2 = self.s[self.i+2:self.i+6]
                            if not re.fullmatch(r'[0-9a-fA-F]{4}', hexs2):
                                raise ParseError()
                            cp2 = int(hexs2, 16)
                            if 0xDC00 <= cp2 <= 0xDFFF:
                                self.i += 6
                                combined = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                out.append(chr(combined))
                                continue
                        # unpaired high surrogate -> keep as surrogate char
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
                self.i += 1

    def parse_number(self):
        start = self.i
        if self.peek() == '-':
            self.i += 1
        # int part
        if self.i >= self.n:
            raise ParseError()
        c = self.s[self.i]
        if c == '0':
            self.i += 1
            if self.i < self.n and self.s[self.i].isdigit():
                raise ParseError()
        elif c.isdigit():
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        else:
            raise ParseError()
        # frac
        if self.i < self.n and self.s[self.i] == '.':
            self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise ParseError()
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        # exp
        if self.i < self.n and self.s[self.i] in 'eE':
            self.i += 1
            if self.i < self.n and self.s[self.i] in '+-':
                self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise ParseError()
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        return self.s[start:self.i]


# ---------- Output ----------

def utf16_key(s):
    return s.encode('utf-16-be')

def escape_string(s):
    out = ['"']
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
        elif o < 0x20:
            out.append('\\u%04x' % o)
        elif 0xD800 <= o <= 0xDFFF:
            out.append('\\u%04x' % o)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)

def render(val, indent=0):
    kind = val[0]
    if kind == 'obj':
        members = val[1]
        if not members:
            return '{}'
        keys = sorted(members.keys(), key=utf16_key)
        lines = ['{']
        pad = '  ' * (indent + 1)
        for idx, k in enumerate(keys):
            v = render(members[k], indent + 1)
            comma = ',' if idx < len(keys) - 1 else ''
            lines.append(pad + escape_string(k) + ': ' + v + comma)
        lines.append('  ' * indent + '}')
        return '\n'.join(lines)
    elif kind == 'arr':
        elems = val[1]
        if not elems:
            return '[]'
        lines = ['[']
        pad = '  ' * (indent + 1)
        for idx, e in enumerate(elems):
            v = render(e, indent + 1)
            comma = ',' if idx < len(elems) - 1 else ''
            lines.append(pad + v + comma)
        lines.append('  ' * indent + ']')
        return '\n'.join(lines)
    elif kind == 'str':
        return escape_string(val[1])
    elif kind == 'num':
        return val[1]
    elif kind == 'lit':
        return val[1]
    raise ValueError(kind)


def process(text):
    try:
        p = Parser(text)
        val = p.parse()
        return render(val) + '\n'
    except ParseError:
        return 'ERR\n'


# ---------- Self test ----------

def selftest():
    # basic example
    inp = '{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}'
    exp = '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}\n'
    assert process(inp) == exp, process(inp)

    # trailing comma
    assert process('[1,]') == 'ERR\n'
    assert process('{"a":1,}') == 'ERR\n'

    # leading zeros
    assert process('01') == 'ERR\n'
    assert process('-01') == 'ERR\n'

    # 1. and .5
    assert process('1.') == 'ERR\n'
    assert process('.5') == 'ERR\n'

    # unknown escape
    assert process('"\\x"') == 'ERR\n'

    # raw control char
    assert process('"\x01"') == 'ERR\n'

    # trailing garbage
    assert process('1 2') == 'ERR\n'
    assert process('true false') == 'ERR\n'

    # empty input
    assert process('') == 'ERR\n'
    assert process('   \n\t ') == 'ERR\n'

    # duplicate keys last wins
    assert process('{"a":1,"a":2}') == '{\n  "a": 2\n}\n'

    # number text preserved
    assert process('1.50') == '1.50\n'
    assert process('1e5') == '1e5\n'
    assert process('-0') == '-0\n'
    assert process('1E+5') == '1E+5\n'

    # empty containers
    assert process('{}') == '{}\n'
    assert process('[]') == '[]\n'

    # nested empty
    assert process('[[]]') == '[\n  []\n]\n'
    assert process('{"a":{}}') == '{\n  "a": {}\n}\n'

    # key sorting by UTF-16 code units
    # 'Z' (0x5A) < 'a' (0x61) < 'é' (0xE9)
    assert process('{"é":1,"a":2,"Z":3}') == '{\n  "Z": 3,\n  "a": 2,\n  "é": 1\n}\n'
    # astral char sorts before BMP char with higher code unit? 
    # U+1F600 in UTF-16 is D83D DE00, high surrogate 0xD83D > 0xE9? no, 0xD83D > 0xE9
    # so "é" (0xE9) < "\U0001F600" (0xD83D...)
    assert process('{"\U0001F600":1,"é":2}') == '{\n  "é": 2,\n  "\U0001F600": 1\n}\n'

    # string escapes
    assert process('"a\\/b"') == '"a/b"\n'
    assert process('"\\b\\f"') == '"\\u0008\\u000c"\n'
    assert process('"\\t\\r\\n"') == '"\\t\\r\\n"\n'
    assert process('"\\"\\\\"') == '"\\"\\\\"\n'

    # unicode escape
    assert process('"\\u0041"') == '"A"\n'
    assert process('"\\u00e9"') == '"é"\n'

    # surrogate pair
    assert process('"\\ud83d\\ude00"') == '"\U0001F600"\n'

    # unpaired surrogate becomes \uXXXX lowercase
    assert process('"\\ud83d"') == '"\\ud83d"\n'
    assert process('"\\ude00"') == '"\\ude00"\n'

    # lowercase hex in output
    assert process('"\\u001F"') == '"\\u001f"\n'

    # whitespace around
    assert process('  \n\t1 \r\n ') == '1\n'

    # array order preserved
    assert process('[3,1,2]') == '[\n  3,\n  1,\n  2\n]\n'

    # nested indentation
    assert process('{"a":[1,{"b":2}]}') == '{\n  "a": [\n    1,\n    {\n      "b": 2\n    }\n  ]\n}\n'

    # true/false/null
    assert process('[true,false,null]') == '[\n  true,\n  false,\n  null\n]\n'

    # negative exponent
    assert process('-1.5e-10') == '-1.5e-10\n'

    # invalid numbers
    assert process('1e') == 'ERR\n'
    assert process('1e+') == 'ERR\n'
    assert process('-') == 'ERR\n'
    assert process('+1') == 'ERR\n'
    assert process('Infinity') == 'ERR\n'
    assert process('NaN') == 'ERR\n'

    # invalid literals
    assert process('tru') == 'ERR\n'
    assert process('nul') == 'ERR\n'
    assert process('True') == 'ERR\n'

    # object without value
    assert process('{"a":}') == 'ERR\n'
    assert process('{"a"}') == 'ERR\n'
    assert process('{a:1}') == 'ERR\n'

    # array missing comma
    assert process('[1 2]') == 'ERR\n'

    # object missing comma
    assert process('{"a":1 "b":2}') == 'ERR\n'

    # single values
    assert process('"hi"') == '"hi"\n'
    assert process('42') == '42\n'
    assert process('null') == 'null\n'

    # non-ASCII passes through
    assert process('"héllo"') == '"héllo"\n'

    # forward slash not escaped
    assert process('"/"') == '"/"\n'

    # \u0000 becomes escaped
    assert process('"\\u0000"') == '"\\u0000"\n'

    # key with escapes
    assert process('{"a\\nb":1}') == '{\n  "a\\nb": 1\n}\n'

    # deep nesting
    assert process('[[[1]]]') == '[\n  [\n    [\n      1\n    ]\n  ]\n]\n'

    # empty string
    assert process('""') == '""\n'

    # whitespace-only inside containers
    assert process('[ ]') == '[]\n'
    assert process('{ }') == '{}\n'

    # number with all parts
    assert process('-0.0e+0') == '-0.0e+0\n'

    # multiple values invalid
    assert process('{} {}') == 'ERR\n'

    # colon missing
    assert process('{"a" 1}') == 'ERR\n'

    # string with escaped backslash then quote
    assert process('"\\\\"') == '"\\\\"\n'

    # uppercase hex in input accepted
    assert process('"\\u00E9"') == '"é"\n'


if __name__ == "__main__":
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write('ERR\n')
    else:
        sys.stdout.write(process(text))
