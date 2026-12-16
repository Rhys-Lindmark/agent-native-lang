import sys
import json
import re

def parse_json(s):
    # We'll implement a strict JSON parser that preserves number text.
    # Returns (value, index) or raises ValueError.
    n = len(s)

    def skip_ws(i):
        while i < n and s[i] in ' \t\r\n':
            i += 1
        return i

    def parse_value(i):
        i = skip_ws(i)
        if i >= n:
            raise ValueError("unexpected end")
        c = s[i]
        if c == '{':
            return parse_object(i)
        elif c == '[':
            return parse_array(i)
        elif c == '"':
            return parse_string(i)
        elif c == 't':
            if s[i:i+4] == 'true':
                return ('true', i+4)
            raise ValueError("bad literal")
        elif c == 'f':
            if s[i:i+5] == 'false':
                return ('false', i+5)
            raise ValueError("bad literal")
        elif c == 'n':
            if s[i:i+4] == 'null':
                return ('null', i+4)
            raise ValueError("bad literal")
        elif c == '-' or c.isdigit():
            return parse_number(i)
        else:
            raise ValueError("unexpected char")

    def parse_number(i):
        start = i
        if s[i] == '-':
            i += 1
            if i >= n or not s[i].isdigit():
                raise ValueError("bad number")
        if s[i] == '0':
            i += 1
            if i < n and s[i].isdigit():
                raise ValueError("leading zero")
        else:
            if not s[i].isdigit():
                raise ValueError("bad number")
            while i < n and s[i].isdigit():
                i += 1
        if i < n and s[i] == '.':
            i += 1
            if i >= n or not s[i].isdigit():
                raise ValueError("bad fraction")
            while i < n and s[i].isdigit():
                i += 1
        if i < n and s[i] in 'eE':
            i += 1
            if i < n and s[i] in '+-':
                i += 1
            if i >= n or not s[i].isdigit():
                raise ValueError("bad exponent")
            while i < n and s[i].isdigit():
                i += 1
        return ('num', s[start:i], i)

    def parse_string(i):
        # s[i] == '"'
        i += 1
        parts = []
        while True:
            if i >= n:
                raise ValueError("unterminated string")
            c = s[i]
            if c == '"':
                i += 1
                break
            elif c == '\\':
                i += 1
                if i >= n:
                    raise ValueError("bad escape")
                e = s[i]
                if e == '"':
                    parts.append('"'); i += 1
                elif e == '\\':
                    parts.append('\\'); i += 1
                elif e == '/':
                    parts.append('/'); i += 1
                elif e == 'b':
                    parts.append('\b'); i += 1
                elif e == 'f':
                    parts.append('\f'); i += 1
                elif e == 'n':
                    parts.append('\n'); i += 1
                elif e == 'r':
                    parts.append('\r'); i += 1
                elif e == 't':
                    parts.append('\t'); i += 1
                elif e == 'u':
                    if i + 4 >= n:
                        raise ValueError("bad unicode escape")
                    hexs = s[i+1:i+5]
                    if not re.fullmatch(r'[0-9a-fA-F]{4}', hexs):
                        raise ValueError("bad unicode escape")
                    code = int(hexs, 16)
                    i += 5
                    # check for surrogate pair
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate, try to combine with following low surrogate
                        if i + 1 < n and s[i] == '\\' and s[i+1] == 'u':
                            if i + 5 < n:
                                hexs2 = s[i+2:i+6]
                                if re.fullmatch(r'[0-9a-fA-F]{4}', hexs2):
                                    code2 = int(hexs2, 16)
                                    if 0xDC00 <= code2 <= 0xDFFF:
                                        combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                        parts.append(chr(combined))
                                        i += 6
                                        continue
                        # unpaired high surrogate
                        parts.append(chr(code))
                    elif 0xDC00 <= code <= 0xDFFF:
                        # unpaired low surrogate
                        parts.append(chr(code))
                    else:
                        parts.append(chr(code))
                else:
                    raise ValueError("bad escape")
            elif ord(c) < 0x20:
                raise ValueError("control char in string")
            else:
                parts.append(c)
                i += 1
        return ('str', ''.join(parts), i)

    def parse_object(i):
        i += 1  # skip {
        i = skip_ws(i)
        members = {}
        if i < n and s[i] == '}':
            return ('obj', members, i+1)
        while True:
            i = skip_ws(i)
            if i >= n or s[i] != '"':
                raise ValueError("expected key")
            key_res = parse_string(i)
            key = key_res[1]
            i = key_res[2]
            i = skip_ws(i)
            if i >= n or s[i] != ':':
                raise ValueError("expected colon")
            i += 1
            val_res = parse_value(i)
            members[key] = val_res
            i = val_res[-1]
            i = skip_ws(i)
            if i >= n:
                raise ValueError("unexpected end")
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == '}':
                i += 1
                break
            else:
                raise ValueError("expected , or }")
        return ('obj', members, i)

    def parse_array(i):
        i += 1  # skip [
        i = skip_ws(i)
        items = []
        if i < n and s[i] == ']':
            return ('arr', items, i+1)
        while True:
            val_res = parse_value(i)
            items.append(val_res)
            i = val_res[-1]
            i = skip_ws(i)
            if i >= n:
                raise ValueError("unexpected end")
            if s[i] == ',':
                i += 1
                continue
            elif s[i] == ']':
                i += 1
                break
            else:
                raise ValueError("expected , or ]")
        return ('arr', items, i)

    i = skip_ws(0)
    res = parse_value(i)
    i = skip_ws(res[-1])
    if i != n:
        raise ValueError("trailing garbage")
    return res


def format_string(s):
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


def utf16_key(s):
    # sort key comparing UTF-16 code units
    return s.encode('utf-16-be', 'surrogatepass')


def render(node, indent=0):
    kind = node[0]
    pad = '  ' * indent
    if kind == 'num':
        return node[1]
    if kind == 'true':
        return 'true'
    if kind == 'false':
        return 'false'
    if kind == 'null':
        return 'null'
    if kind == 'str':
        return format_string(node[1])
    if kind == 'obj':
        members = node[1]
        if not members:
            return '{}'
        keys = sorted(members.keys(), key=utf16_key)
        lines = ['{']
        for idx, k in enumerate(keys):
            val_str = render(members[k], indent + 1)
            comma = ',' if idx < len(keys) - 1 else ''
            lines.append('  ' * (indent + 1) + format_string(k) + ': ' + val_str + comma)
        lines.append(pad + '}')
        return '\n'.join(lines)
    if kind == 'arr':
        items = node[1]
        if not items:
            return '[]'
        lines = ['[']
        for idx, it in enumerate(items):
            val_str = render(it, indent + 1)
            comma = ',' if idx < len(items) - 1 else ''
            lines.append('  ' * (indent + 1) + val_str + comma)
        lines.append(pad + ']')
        return '\n'.join(lines)
    raise ValueError("bad node")


def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        print("ERR")
        return
    try:
        node = parse_json(text)
    except (ValueError, RecursionError):
        print("ERR")
        return
    try:
        out = render(node)
    except RecursionError:
        print("ERR")
        return
    sys.stdout.write(out + '\n')


if __name__ == '__main__':
    main()
