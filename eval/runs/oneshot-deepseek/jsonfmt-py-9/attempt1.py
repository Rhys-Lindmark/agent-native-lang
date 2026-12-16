import sys
import json
import re


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, s):
        self.s = s
        self.n = len(s)
        self.i = 0

    def skip_ws(self):
        while self.i < self.n and self.s[self.i] in ' \t\r\n':
            self.i += 1

    def peek(self):
        if self.i < self.n:
            return self.s[self.i]
        return None

    def parse(self):
        self.skip_ws()
        v = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            raise ParseError()
        return v

    def parse_value(self):
        c = self.peek()
        if c is None:
            raise ParseError()
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == 't':
            self.expect_word('true')
            return True
        if c == 'f':
            self.expect_word('false')
            return False
        if c == 'n':
            self.expect_word('null')
            return None
        if c == '-' or ('0' <= c <= '9'):
            return self.parse_number()
        raise ParseError()

    def expect_word(self, w):
        if self.s[self.i:self.i + len(w)] != w:
            raise ParseError()
        self.i += len(w)

    def parse_number(self):
        start = self.i
        if self.peek() == '-':
            self.i += 1
        c = self.peek()
        if c is None:
            raise ParseError()
        if c == '0':
            self.i += 1
        elif '1' <= c <= '9':
            self.i += 1
            while self.i < self.n and '0' <= self.s[self.i] <= '9':
                self.i += 1
        else:
            raise ParseError()
        if self.peek() == '.':
            self.i += 1
            c = self.peek()
            if c is None or not ('0' <= c <= '9'):
                raise ParseError()
            while self.i < self.n and '0' <= self.s[self.i] <= '9':
                self.i += 1
        if self.peek() in ('e', 'E'):
            self.i += 1
            if self.peek() in ('+', '-'):
                self.i += 1
            c = self.peek()
            if c is None or not ('0' <= c <= '9'):
                raise ParseError()
            while self.i < self.n and '0' <= self.s[self.i] <= '9':
                self.i += 1
        return ('num', self.s[start:self.i])

    def parse_string(self):
        # returns ('str', decoded_string)
        self.i += 1  # skip "
        out = []
        while True:
            if self.i >= self.n:
                raise ParseError()
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                break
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
                    cp = self.read_hex4()
                    if 0xD800 <= cp <= 0xDBFF:
                        # try low surrogate
                        if self.i + 1 < self.n and self.s[self.i] == '\\' and self.s[self.i + 1] == 'u':
                            save = self.i
                            self.i += 2
                            cp2 = self.read_hex4()
                            if 0xDC00 <= cp2 <= 0xDFFF:
                                code = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                out.append(chr(code))
                            else:
                                # unpaired high surrogate, then the second \u is separate
                                out.append(('surrogate', cp))
                                self.i = save
                        else:
                            out.append(('surrogate', cp))
                    elif 0xDC00 <= cp <= 0xDFFF:
                        out.append(('surrogate', cp))
                    else:
                        out.append(chr(cp))
                else:
                    raise ParseError()
            else:
                if ord(c) < 0x20:
                    raise ParseError()
                out.append(c)
                self.i += 1
        return ('str', out)

    def read_hex4(self):
        if self.i + 4 > self.n:
            raise ParseError()
        h = self.s[self.i:self.i + 4]
        for ch in h:
            if not (('0' <= ch <= '9') or ('a' <= ch <= 'f') or ('A' <= ch <= 'F')):
                raise ParseError()
        self.i += 4
        return int(h, 16)

    def parse_object(self):
        self.i += 1
        obj = {}
        self.skip_ws()
        if self.peek() == '}':
            self.i += 1
            return ('obj', obj)
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise ParseError()
            key = self.parse_string()[1]
            key = self.decode_key(key)
            self.skip_ws()
            if self.peek() != ':':
                raise ParseError()
            self.i += 1
            self.skip_ws()
            val = self.parse_value()
            obj[key] = val
            self.skip_ws()
            c = self.peek()
            if c == ',':
                self.i += 1
                continue
            if c == '}':
                self.i += 1
                break
            raise ParseError()
        return ('obj', obj)

    def decode_key(self, parts):
        # keys with unpaired surrogates: use surrogate for sorting but keep representation
        # We'll build a string; unpaired surrogates represented via chr(cp) (lone surrogate).
        res = []
        for p in parts:
            if isinstance(p, tuple):
                res.append(chr(p[1]))
            else:
                res.append(p)
        return ''.join(res)

    def parse_array(self):
        self.i += 1
        arr = []
        self.skip_ws()
        if self.peek() == ']':
            self.i += 1
            return ('arr', arr)
        while True:
            self.skip_ws()
            v = self.parse_value()
            arr.append(v)
            self.skip_ws()
            c = self.peek()
            if c == ',':
                self.i += 1
                continue
            if c == ']':
                self.i += 1
                break
            raise ParseError()
        return ('arr', arr)


def utf16_key(s):
    # sort by UTF-16 code units
    # encode to utf-16-be with surrogatepass, then take 2-byte units
    b = s.encode('utf-16-be', 'surrogatepass')
    return [b[i] << 8 | b[i + 1] for i in range(0, len(b), 2)]


def encode_string(parts):
    out = ['"']
    for p in parts:
        if isinstance(p, tuple):
            out.append('\\u%04x' % p[1])
        else:
            for ch in p:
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
                else:
                    out.append(ch)
    out.append('"')
    return ''.join(out)


def encode_key(k):
    # k is a python string possibly containing lone surrogates
    out = ['"']
    for ch in k:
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


def emit(v, indent):
    pad = '  ' * indent
    t = v[0]
    if t == 'obj':
        obj = v[1]
        if not obj:
            return '{}'
        keys = sorted(obj.keys(), key=utf16_key)
        lines = ['{']
        for idx, k in enumerate(keys):
            line = pad + '  ' + encode_key(k) + ': ' + emit(obj[k], indent + 1)
            if idx != len(keys) - 1:
                line += ','
            lines.append(line)
        lines.append(pad + '}')
        return '\n'.join(lines)
    if t == 'arr':
        arr = v[1]
        if not arr:
            return '[]'
        lines = ['[']
        for idx, item in enumerate(arr):
            line = pad + '  ' + emit(item, indent + 1)
            if idx != len(arr) - 1:
                line += ','
            lines.append(line)
        lines.append(pad + ']')
        return '\n'.join(lines)
    if t == 'str':
        return encode_string(v[1])
    if t == 'num':
        return v[1]
    if v is True:
        return 'true'
    if v is False:
        return 'false'
    if v is None:
        return 'null'
    raise ParseError()


def main():
    data = sys.stdin.buffer.read()
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write('ERR\n')
        return
    try:
        p = Parser(s)
        v = p.parse()
        out = emit(v, 0)
    except (ParseError, RecursionError):
        sys.stdout.write('ERR\n')
        return
    sys.stdout.write(out + '\n')


if __name__ == '__main__':
    main()
