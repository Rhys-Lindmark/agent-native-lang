import sys
import json

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.n = len(s)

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
        if self.i >= self.n:
            raise ParseError()
        c = self.s[self.i]
        if c == '{':
            return self.parse_object()
        elif c == '[':
            return self.parse_array()
        elif c == '"':
            return self.parse_string()
        elif c == 't':
            if self.s[self.i:self.i+4] == 'true':
                self.i += 4
                return ('true',)
            raise ParseError()
        elif c == 'f':
            if self.s[self.i:self.i+5] == 'false':
                self.i += 5
                return ('false',)
            raise ParseError()
        elif c == 'n':
            if self.s[self.i:self.i+4] == 'null':
                self.i += 4
                return ('null',)
            raise ParseError()
        elif c == '-' or c.isdigit():
            return self.parse_number()
        raise ParseError()

    def parse_number(self):
        start = self.i
        if self.i < self.n and self.s[self.i] == '-':
            self.i += 1
        if self.i >= self.n or not self.s[self.i].isdigit():
            raise ParseError()
        if self.s[self.i] == '0':
            self.i += 1
            if self.i < self.n and self.s[self.i].isdigit():
                raise ParseError()
        else:
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        if self.i < self.n and self.s[self.i] == '.':
            self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise ParseError()
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        if self.i < self.n and self.s[self.i] in 'eE':
            self.i += 1
            if self.i < self.n and self.s[self.i] in '+-':
                self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise ParseError()
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        return ('num', self.s[start:self.i])

    def parse_string(self):
        self.i += 1
        result = []
        while True:
            if self.i >= self.n:
                raise ParseError()
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                return ('str', ''.join(result))
            elif c == '\\':
                self.i += 1
                if self.i >= self.n:
                    raise ParseError()
                e = self.s[self.i]
                if e == '"':
                    result.append('"')
                elif e == '\\':
                    result.append('\\')
                elif e == '/':
                    result.append('/')
                elif e == 'b':
                    result.append('\b')
                elif e == 'f':
                    result.append('\f')
                elif e == 'n':
                    result.append('\n')
                elif e == 'r':
                    result.append('\r')
                elif e == 't':
                    result.append('\t')
                elif e == 'u':
                    if self.i + 4 >= self.n:
                        raise ParseError()
                    h = self.s[self.i+1:self.i+5]
                    if len(h) != 4 or not all(ch in '0123456789abcdefABCDEF' for ch in h):
                        raise ParseError()
                    cp = int(h, 16)
                    self.i += 4
                    if 0xD800 <= cp <= 0xDBFF:
                        if self.i + 6 < self.n and self.s[self.i+1] == '\\' and self.s[self.i+2] == 'u':
                            h2 = self.s[self.i+3:self.i+7]
                            if len(h2) == 4 and all(ch in '0123456789abcdefABCDEF' for ch in h2):
                                cp2 = int(h2, 16)
                                if 0xDC00 <= cp2 <= 0xDFFF:
                                    cp = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                    self.i += 6
                                    result.append(chr(cp))
                                    self.i += 1
                                    continue
                        result.append(chr(cp))
                    else:
                        result.append(chr(cp))
                else:
                    raise ParseError()
                self.i += 1
            elif ord(c) < 0x20:
                raise ParseError()
            else:
                result.append(c)
                self.i += 1

    def parse_object(self):
        self.i += 1
        members = {}
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == '}':
            self.i += 1
            return ('obj', members)
        while True:
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != '"':
                raise ParseError()
            key = self.parse_string()[1]
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ':':
                raise ParseError()
            self.i += 1
            self.skip_ws()
            val = self.parse_value()
            members[key] = val
            self.skip_ws()
            if self.i >= self.n:
                raise ParseError()
            if self.s[self.i] == ',':
                self.i += 1
            elif self.s[self.i] == '}':
                self.i += 1
                return ('obj', members)
            else:
                raise ParseError()

    def parse_array(self):
        self.i += 1
        items = []
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == ']':
            self.i += 1
            return ('arr', items)
        while True:
            self.skip_ws()
            val = self.parse_value()
            items.append(val)
            self.skip_ws()
            if self.i >= self.n:
                raise ParseError()
            if self.s[self.i] == ',':
                self.i += 1
            elif self.s[self.i] == ']':
                self.i += 1
                return ('arr', items)
            else:
                raise ParseError()


def utf16_key(s):
    return s.encode('utf-16-be', 'surrogatepass')


def escape_string(s):
    out = ['"']
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        cp = ord(c)
        if c == '"':
            out.append('\\"')
        elif c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif c == '\r':
            out.append('\\r')
        elif cp < 0x20:
            out.append('\\u%04x' % cp)
        elif 0xD800 <= cp <= 0xDFFF:
            # unpaired surrogate - check if it's paired
            if 0xD800 <= cp <= 0xDBFF and i + 1 < n:
                cp2 = ord(s[i+1])
                if 0xDC00 <= cp2 <= 0xDFFF:
                    out.append(c)
                    out.append(s[i+1])
                    i += 2
                    continue
            out.append('\\u%04x' % cp)
        else:
            out.append(c)
        i += 1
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
            line = pad + escape_string(k) + ': ' + render(members[k], indent + 1)
            if idx < len(keys) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + '}')
        return '\n'.join(lines)
    elif kind == 'arr':
        items = val[1]
        if not items:
            return '[]'
        lines = ['[']
        pad = '  ' * (indent + 1)
        for idx, item in enumerate(items):
            line = pad + render(item, indent + 1)
            if idx < len(items) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + ']')
        return '\n'.join(lines)
    elif kind == 'str':
        return escape_string(val[1])
    elif kind == 'num':
        return val[1]
    elif kind == 'true':
        return 'true'
    elif kind == 'false':
        return 'false'
    elif kind == 'null':
        return 'null'
    raise ParseError()


def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write('ERR\n')
        return
    try:
        parser = Parser(text)
        val = parser.parse()
    except ParseError:
        sys.stdout.write('ERR\n')
        return
    except Exception:
        sys.stdout.write('ERR\n')
        return
    try:
        out = render(val, 0)
    except Exception:
        sys.stdout.write('ERR\n')
        return
    sys.stdout.write(out + '\n')


if __name__ == '__main__':
    main()
