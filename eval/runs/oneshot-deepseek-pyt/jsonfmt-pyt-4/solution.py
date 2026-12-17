import sys

class JSONError(Exception):
    pass

class Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.n = len(s)

    def parse(self):
        self.skip_ws()
        v = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            raise JSONError()
        return v

    def skip_ws(self):
        while self.i < self.n and self.s[self.i] in ' \t\r\n':
            self.i += 1

    def parse_value(self):
        if self.i >= self.n:
            raise JSONError()
        c = self.s[self.i]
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
            return self.parse_number()
        raise JSONError()

    def expect(self, word):
        if self.s[self.i:self.i+len(word)] != word:
            raise JSONError()
        self.i += len(word)

    def parse_object(self):
        self.i += 1
        self.skip_ws()
        members = {}
        if self.i < self.n and self.s[self.i] == '}':
            self.i += 1
            return ('obj', members)
        while True:
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != '"':
                raise JSONError()
            key = self.parse_string()
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ':':
                raise JSONError()
            self.i += 1
            self.skip_ws()
            val = self.parse_value()
            members[key] = val
            self.skip_ws()
            if self.i >= self.n:
                raise JSONError()
            if self.s[self.i] == ',':
                self.i += 1
                continue
            if self.s[self.i] == '}':
                self.i += 1
                return ('obj', members)
            raise JSONError()

    def parse_array(self):
        self.i += 1
        self.skip_ws()
        elems = []
        if self.i < self.n and self.s[self.i] == ']':
            self.i += 1
            return ('arr', elems)
        while True:
            self.skip_ws()
            elems.append(self.parse_value())
            self.skip_ws()
            if self.i >= self.n:
                raise JSONError()
            if self.s[self.i] == ',':
                self.i += 1
                continue
            if self.s[self.i] == ']':
                self.i += 1
                return ('arr', elems)
            raise JSONError()

    def parse_string(self):
        self.i += 1
        out = []
        while True:
            if self.i >= self.n:
                raise JSONError()
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                return ''.join(out)
            if c == '\\':
                self.i += 1
                if self.i >= self.n:
                    raise JSONError()
                e = self.s[self.i]
                # Simple escapes: consume the escape letter.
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
                    # parse_hex4 advances self.i past the 4 hex digits.
                    # Note: at this point self.i points at 'u'.
                    self.i += 1
                    cp = self.parse_hex4()
                    if 0xD800 <= cp <= 0xDBFF:
                        if (self.i + 1 < self.n and self.s[self.i] == '\\'
                                and self.s[self.i+1] == 'u'):
                            save = self.i
                            self.i += 2
                            low = self.parse_hex4()
                            if 0xDC00 <= low <= 0xDFFF:
                                cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00)
                                out.append(chr(cp))
                            else:
                                out.append(chr(cp))
                                out.append(chr(low))
                        else:
                            out.append(chr(cp))
                    else:
                        out.append(chr(cp))
                else:
                    raise JSONError()
            else:
                if ord(c) < 0x20:
                    raise JSONError()
                out.append(c)
                self.i += 1

    def parse_hex4(self):
        if self.i + 4 > self.n:
            raise JSONError()
        h = self.s[self.i:self.i+4]
        for ch in h:
            if ch not in '0123456789abcdefABCDEF':
                raise JSONError()
        self.i += 4
        return int(h, 16)

    def parse_number(self):
        start = self.i
        if self.s[self.i] == '-':
            self.i += 1
        if self.i >= self.n:
            raise JSONError()
        if self.s[self.i] == '0':
            self.i += 1
        elif self.s[self.i].isdigit() and self.s[self.i] != '0':
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        else:
            raise JSONError()
        if self.i < self.n and self.s[self.i] == '.':
            self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise JSONError()
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        if self.i < self.n and self.s[self.i] in 'eE':
            self.i += 1
            if self.i < self.n and self.s[self.i] in '+-':
                self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise JSONError()
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        return ('num', self.s[start:self.i])


def utf16_key(s):
    key = []
    for ch in s:
        cp = ord(ch)
        if cp > 0xFFFF:
            cp -= 0x10000
            key.append(0xD800 + (cp >> 10))
            key.append(0xDC00 + (cp & 0x3FF))
        else:
            key.append(cp)
    return key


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
    pad = '  ' * indent
    if kind == 'lit':
        return value[1]
    if kind == 'num':
        return value[1]
    if kind == 'str':
        return encode_string(value[1])
    if kind == 'arr':
        elems = value[1]
        if not elems:
            return '[]'
        lines = ['[']
        inner = '  ' * (indent + 1)
        for idx, el in enumerate(elems):
            line = inner + render(el, indent + 1)
            if idx != len(elems) - 1:
                line += ','
            lines.append(line)
        lines.append(pad + ']')
        return '\n'.join(lines)
    if kind == 'obj':
        members = value[1]
        if not members:
            return '{}'
        keys = sorted(members.keys(), key=utf16_key)
        lines = ['{']
        inner = '  ' * (indent + 1)
        for idx, k in enumerate(keys):
            line = inner + encode_string(k) + ': ' + render(members[k], indent + 1)
            if idx != len(keys) - 1:
                line += ','
            lines.append(line)
        lines.append(pad + '}')
        return '\n'.join(lines)
    raise JSONError()


def canonicalize(text):
    p = Parser(text)
    v = p.parse()
    return render(v)


def selftest():
    # Empty/whitespace-only input is invalid.
    for bad in ['', '   ', '\n\t']:
        try:
            canonicalize(bad)
            assert False
        except JSONError:
            pass

    # Trailing garbage invalid.
    try:
        canonicalize('1 2'); assert False
    except JSONError:
        pass

    # Trailing comma invalid.
    for bad in ['[1,]', '{"a":1,}']:
        try:
            canonicalize(bad); assert False
        except JSONError:
            pass

    # Leading zeros, bare dot, trailing dot invalid.
    for bad in ['01', '1.', '.5', '-01', '1e', '1e+', '+1']:
        try:
            canonicalize(bad); assert False
        except JSONError:
            pass

    # Unknown escapes invalid.
    try:
        canonicalize('"\\x"'); assert False
    except JSONError:
        pass

    # Raw control char in string invalid.
    try:
        canonicalize('"a\x01b"'); assert False
    except JSONError:
        pass

    # Numbers preserve text.
    assert canonicalize('1.50') == '1.50'
    assert canonicalize('1e5') == '1e5'
    assert canonicalize('-0') == '-0'
    assert canonicalize('0') == '0'

    # Literals.
    assert canonicalize('true') == 'true'
    assert canonicalize('false') == 'false'
    assert canonicalize('null') == 'null'

    # Empty containers.
    assert canonicalize('{}') == '{}'
    assert canonicalize('[]') == '[]'

    # Duplicate keys: last wins.
    assert canonicalize('{"a":1,"a":2}') == '{\n  "a": 2\n}'

    # Key sorting by UTF-16 code units.
    assert canonicalize('{"\uffff":1,"\U00010000":2}') == '{\n  "\U00010000": 2,\n  "\uffff": 1\n}'

    # String escapes.
    assert canonicalize('"a\\u00e9\\n"') == '"aé\\n"'
    assert canonicalize('"\\/"') == '"/"'
    assert canonicalize('"\\u0001"') == '"\\u0001"'
    assert canonicalize('"\\t\\r"') == '"\\t\\r"'

    # Surrogate pair decoding.
    assert canonicalize('"\\ud83d\\ude00"') == '"😀"'

    # Unpaired surrogate preserved as escape.
    assert canonicalize('"\\ud83d"') == '"\\ud83d"'

    # Nested example from task.
    out = canonicalize('{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}')
    expected = '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}'
    assert out == expected, out

    # Whitespace tolerance.
    assert canonicalize('  [ 1 , 2 ]  ') == '[\n  1,\n  2\n]'


def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        print('ERR')
        return
    try:
        result = canonicalize(text)
    except JSONError:
        print('ERR')
        return
    sys.stdout.write(result + '\n')


if __name__ == '__main__':
    main()
