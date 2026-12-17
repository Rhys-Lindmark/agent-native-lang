import sys, re

sys.setrecursionlimit(1000000)
NUM = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?')
WS = ' \t\r\n'


class Err(Exception):
    pass


def parse(s):
    n = len(s)
    pos = 0

    def skip(i):
        while i < n and s[i] in WS:
            i += 1
        return i

    def pstr(i):
        # s[i] == '"'
        i += 1
        out = []
        while True:
            if i >= n:
                raise Err
            c = s[i]
            if c == '"':
                return ''.join(out), i + 1
            if c == '\\':
                i += 1
                if i >= n:
                    raise Err
                e = s[i]
                if e in '"\\/':
                    out.append(e)
                elif e == 'n':
                    out.append('\n')
                elif e == 't':
                    out.append('\t')
                elif e == 'r':
                    out.append('\r')
                elif e == 'b':
                    out.append('\b')
                elif e == 'f':
                    out.append('\f')
                elif e == 'u':
                    h = s[i + 1:i + 5]
                    if len(h) != 4 or not all(x in '0123456789abcdefABCDEF' for x in h):
                        raise Err
                    out.append(chr(int(h, 16)))
                    i += 4
                else:
                    raise Err
                i += 1
            elif ord(c) < 0x20:
                raise Err
            else:
                out.append(c)
                i += 1

    def val(i):
        i = skip(i)
        if i >= n:
            raise Err
        c = s[i]
        if c == '{':
            d = {}
            i = skip(i + 1)
            if i < n and s[i] == '}':
                return d, i + 1
            while True:
                i = skip(i)
                if i >= n or s[i] != '"':
                    raise Err
                k, i = pstr(i)
                i = skip(i)
                if i >= n or s[i] != ':':
                    raise Err
                v, i = val(i + 1)
                d[k] = v
                i = skip(i)
                if i >= n:
                    raise Err
                if s[i] == ',':
                    i += 1
                elif s[i] == '}':
                    return d, i + 1
                else:
                    raise Err
        if c == '[':
            a = []
            i = skip(i + 1)
            if i < n and s[i] == ']':
                return a, i + 1
            while True:
                v, i = val(i)
                a.append(v)
                i = skip(i)
                if i >= n:
                    raise Err
                if s[i] == ',':
                    i += 1
                elif s[i] == ']':
                    return a, i + 1
                else:
                    raise Err
        if c == '"':
            v, i = pstr(i)
            return ('S', v), i
        for lit, v in (('true', True), ('false', False), ('null', None)):
            if s.startswith(lit, i):
                return ('L', lit), i + len(lit)
        m = NUM.match(s, i)
        if m and m.end() > i:
            return ('N', m.group()), m.end()
        raise Err

    v, i = val(0)
    if skip(i) != n:
        raise Err
    return v


def esc(s):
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
        elif o < 0x20 or 0xD800 <= o <= 0xDFFF:
            out.append('\\u%04x' % o)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)


def fix(s):
    # combine surrogate pairs produced by \u escapes
    if any(0xD800 <= ord(c) <= 0xDFFF for c in s):
        return s.encode('utf-16-le', 'surrogatepass').decode('utf-16-le', 'surrogatepass')
    return s


def fmt(v, ind):
    if isinstance(v, dict):
        if not v:
            return '{}'
        items = {}
        for k, x in v.items():
            items[fix(k)] = x
        keys = sorted(items, key=lambda k: k.encode('utf-16-be', 'surrogatepass'))
        p = '  ' * (ind + 1)
        return '{\n' + ',\n'.join(p + esc(k) + ': ' + fmt(items[k], ind + 1) for k in keys) + '\n' + '  ' * ind + '}'
    if isinstance(v, list):
        if not v:
            return '[]'
        p = '  ' * (ind + 1)
        return '[\n' + ',\n'.join(p + fmt(x, ind + 1) for x in v) + '\n' + '  ' * ind + ']'
    if v[0] == 'S':
        return esc(fix(v[1]))
    return v[1]


def main():
    data = sys.stdin.buffer.read()
    try:
        s = data.decode('utf-8')
        out = fmt(parse(s), 0) + '\n'
    except (Err, UnicodeDecodeError, RecursionError):
        out = 'ERR\n'
    sys.stdout.buffer.write(out.encode('utf-8', 'surrogatepass'))


main()
