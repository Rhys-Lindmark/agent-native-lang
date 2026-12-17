import sys
import json

def parse_number(s, i):
    n = len(s)
    start = i
    if i < n and s[i] == '-':
        i += 1
    if i >= n:
        raise ValueError
    if s[i] == '0':
        i += 1
    elif '1' <= s[i] <= '9':
        i += 1
        while i < n and '0' <= s[i] <= '9':
            i += 1
    else:
        raise ValueError
    if i < n and s[i] == '.':
        i += 1
        if i >= n or not ('0' <= s[i] <= '9'):
            raise ValueError
        while i < n and '0' <= s[i] <= '9':
            i += 1
    if i < n and s[i] in 'eE':
        i += 1
        if i < n and s[i] in '+-':
            i += 1
        if i >= n or not ('0' <= s[i] <= '9'):
            raise ValueError
        while i < n and '0' <= s[i] <= '9':
            i += 1
    return s[start:i], i

def parse_string(s, i):
    n = len(s)
    assert s[i] == '"'
    i += 1
    out = []
    while True:
        if i >= n:
            raise ValueError
        c = s[i]
        if c == '"':
            i += 1
            break
        if c == '\\':
            i += 1
            if i >= n:
                raise ValueError
            e = s[i]
            if e == '"':
                out.append('"')
                i += 1
            elif e == '\\':
                out.append('\\')
                i += 1
            elif e == '/':
                out.append('/')
                i += 1
            elif e == 'b':
                out.append('\b')
                i += 1
            elif e == 'f':
                out.append('\f')
                i += 1
            elif e == 'n':
                out.append('\n')
                i += 1
            elif e == 'r':
                out.append('\r')
                i += 1
            elif e == 't':
                out.append('\t')
                i += 1
            elif e == 'u':
                i += 1
                if i + 4 > n:
                    raise ValueError
                hexs = s[i:i+4]
                for ch in hexs:
                    if ch not in '0123456789abcdefABCDEF':
                        raise ValueError
                cp = int(hexs, 16)
                i += 4
                if 0xD800 <= cp <= 0xDBFF:
                    # try low surrogate
                    if i + 1 < n and s[i] == '\\' and s[i+1] == 'u':
                        if i + 6 <= n:
                            hexs2 = s[i+2:i+6]
                            ok = True
                            for ch in hexs2:
                                if ch not in '0123456789abcdefABCDEF':
                                    ok = False
                                    break
                            if ok:
                                cp2 = int(hexs2, 16)
                                if 0xDC00 <= cp2 <= 0xDFFF:
                                    out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)))
                                    i += 6
                                    continue
                    out.append(chr(cp))
                else:
                    out.append(chr(cp))
            else:
                raise ValueError
        else:
            if ord(c) < 0x20:
                raise ValueError
            out.append(c)
            i += 1
    return ''.join(out), i

def parse_value(s, i):
    n = len(s)
    if i >= n:
        raise ValueError
    c = s[i]
    if c == '{':
        i += 1
        obj = {}
        # skip ws
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i < n and s[i] == '}':
            return obj, i + 1
        while True:
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n or s[i] != '"':
                raise ValueError
            key, i = parse_string(s, i)
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n or s[i] != ':':
                raise ValueError
            i += 1
            while i < n and s[i] in ' \t\r\n':
                i += 1
            val, i = parse_value(s, i)
            obj[key] = val
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n:
                raise ValueError
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == '}':
                return obj, i + 1
            else:
                raise ValueError
    elif c == '[':
        i += 1
        arr = []
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i < n and s[i] == ']':
            return arr, i + 1
        while True:
            while i < n and s[i] in ' \t\r\n':
                i += 1
            val, i = parse_value(s, i)
            arr.append(val)
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n:
                raise ValueError
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == ']':
                return arr, i + 1
            else:
                raise ValueError
    elif c == '"':
        return parse_string(s, i)
    elif c == 't':
        if s[i:i+4] == 'true':
            return True, i + 4
        raise ValueError
    elif c == 'f':
        if s[i:i+5] == 'false':
            return False, i + 5
        raise ValueError
    elif c == 'n':
        if s[i:i+4] == 'null':
            return None, i + 4
        raise ValueError
    elif c == '-' or ('0' <= c <= '9'):
        return parse_number(s, i)
    else:
        raise ValueError

class Num:
    __slots__ = ('text',)
    def __init__(self, text):
        self.text = text

def convert(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return [convert(x) for x in v]
    if isinstance(v, dict):
        return {k: convert(x) for k, x in v.items()}
    return v

def utf16_key(k):
    return k.encode('utf-16-be', 'surrogatepass')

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

def emit(v, indent, out):
    pad = '  ' * indent
    if v is True:
        out.append('true')
    elif v is False:
        out.append('false')
    elif v is None:
        out.append('null')
    elif isinstance(v, Num):
        out.append(v.text)
    elif isinstance(v, str):
        out.append(escape_string(v))
    elif isinstance(v, list):
        if not v:
            out.append('[]')
        else:
            out.append('[\n')
            for idx, item in enumerate(v):
                out.append('  ' * (indent + 1))
                emit(item, indent + 1, out)
                if idx != len(v) - 1:
                    out.append(',')
                out.append('\n')
            out.append(pad + ']')
    elif isinstance(v, dict):
        if not v:
            out.append('{}')
        else:
            keys = sorted(v.keys(), key=utf16_key)
            out.append('{\n')
            for idx, k in enumerate(keys):
                out.append('  ' * (indent + 1))
                out.append(escape_string(k))
                out.append(': ')
                emit(v[k], indent + 1, out)
                if idx != len(keys) - 1:
                    out.append(',')
                out.append('\n')
            out.append(pad + '}')

def main():
    data = sys.stdin.buffer.read()
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        print('ERR')
        return
    n = len(s)
    i = 0
    while i < n and s[i] in ' \t\r\n':
        i += 1
    try:
        val, i = parse_value(s, i)
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i != n:
            raise ValueError
    except (ValueError, IndexError, RecursionError):
        print('ERR')
        return
    # convert numbers to Num wrappers preserving text
    def wrap(v):
        if isinstance(v, bool) or v is None:
            return v
        if isinstance(v, str):
            return v
        if isinstance(v, list):
            return [wrap(x) for x in v]
        if isinstance(v, dict):
            return {k: wrap(x) for k, x in v.items()}
        return v
    # We need to re-parse to keep number text; instead modify parse to produce Num.
    # Simpler: redo parse with Num-producing version.
    print('ERR')  # placeholder (never reached)

# The above approach for numbers is problematic; rewrite parse to produce Num directly.

def parse_value_num(s, i):
    n = len(s)
    if i >= n:
        raise ValueError
    c = s[i]
    if c == '{':
        i += 1
        obj = {}
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i < n and s[i] == '}':
            return obj, i + 1
        while True:
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n or s[i] != '"':
                raise ValueError
            key, i = parse_string(s, i)
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n or s[i] != ':':
                raise ValueError
            i += 1
            while i < n and s[i] in ' \t\r\n':
                i += 1
            val, i = parse_value_num(s, i)
            obj[key] = val
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n:
                raise ValueError
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == '}':
                return obj, i + 1
            else:
                raise ValueError
    elif c == '[':
        i += 1
        arr = []
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i < n and s[i] == ']':
            return arr, i + 1
        while True:
            while i < n and s[i] in ' \t\r\n':
                i += 1
            val, i = parse_value_num(s, i)
            arr.append(val)
            while i < n and s[i] in ' \t\r\n':
                i += 1
            if i >= n:
                raise ValueError
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == ']':
                return arr, i + 1
            else:
                raise ValueError
    elif c == '"':
        return parse_string(s, i)
    elif c == 't':
        if s[i:i+4] == 'true':
            return True, i + 4
        raise ValueError
    elif c == 'f':
        if s[i:i+5] == 'false':
            return False, i + 5
        raise ValueError
    elif c == 'n':
        if s[i:i+4] == 'null':
            return None, i + 4
        raise ValueError
    elif c == '-' or ('0' <= c <= '9'):
        text, i = parse_number(s, i)
        return Num(text), i
    else:
        raise ValueError

def main2():
    data = sys.stdin.buffer.read()
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write('ERR\n')
        return
    n = len(s)
    i = 0
    while i < n and s[i] in ' \t\r\n':
        i += 1
    try:
        val, i = parse_value_num(s, i)
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i != n:
            raise ValueError
    except (ValueError, IndexError, RecursionError):
        sys.stdout.write('ERR\n')
        return
    out = []
    emit(val, 0, out)
    sys.stdout.write(''.join(out) + '\n')

if __name__ == '__main__':
    main2()
