import sys
import json

def fail():
    sys.stdout.write("ERR\n")
    sys.exit(0)

def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        fail()

    # Strict JSON parsing with custom checks
    # We'll implement a recursive descent parser to enforce rules strictly.
    s = text
    n = len(s)
    i = 0

    def skip_ws():
        nonlocal i
        while i < n and s[i] in ' \t\r\n':
            i += 1

    def parse_value():
        nonlocal i
        skip_ws()
        if i >= n:
            raise ValueError
        c = s[i]
        if c == '{':
            return parse_object()
        elif c == '[':
            return parse_array()
        elif c == '"':
            return parse_string()
        elif c == 't':
            if s[i:i+4] == 'true':
                i += 4
                return True
            raise ValueError
        elif c == 'f':
            if s[i:i+5] == 'false':
                i += 5
                return False
            raise ValueError
        elif c == 'n':
            if s[i:i+4] == 'null':
                i += 4
                return None
            raise ValueError
        elif c == '-' or c.isdigit():
            return parse_number()
        else:
            raise ValueError

    def parse_number():
        nonlocal i
        start = i
        if s[i] == '-':
            i += 1
            if i >= n:
                raise ValueError
        # int part
        if i < n and s[i] == '0':
            i += 1
        elif i < n and s[i] in '123456789':
            i += 1
            while i < n and s[i].isdigit():
                i += 1
        else:
            raise ValueError
        # frac
        if i < n and s[i] == '.':
            i += 1
            if i >= n or not s[i].isdigit():
                raise ValueError
            while i < n and s[i].isdigit():
                i += 1
        # exp
        if i < n and s[i] in 'eE':
            i += 1
            if i < n and s[i] in '+-':
                i += 1
            if i >= n or not s[i].isdigit():
                raise ValueError
            while i < n and s[i].isdigit():
                i += 1
        return ('NUM', s[start:i])

    def parse_string():
        nonlocal i
        # s[i] == '"'
        i += 1
        chars = []
        while i < n:
            c = s[i]
            if c == '"':
                i += 1
                return ('STR', ''.join(chars))
            elif c == '\\':
                i += 1
                if i >= n:
                    raise ValueError
                esc = s[i]
                if esc == '"':
                    chars.append('"')
                elif esc == '\\':
                    chars.append('\\')
                elif esc == '/':
                    chars.append('/')
                elif esc == 'b':
                    chars.append('\b')
                elif esc == 'f':
                    chars.append('\f')
                elif esc == 'n':
                    chars.append('\n')
                elif esc == 'r':
                    chars.append('\r')
                elif esc == 't':
                    chars.append('\t')
                elif esc == 'u':
                    if i + 4 >= n:
                        raise ValueError
                    hexs = s[i+1:i+5]
                    if len(hexs) != 4 or any(ch not in '0123456789abcdefABCDEF' for ch in hexs):
                        raise ValueError
                    code = int(hexs, 16)
                    i += 4
                    # check for surrogate pair
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate, expect low
                        if i + 6 < n and s[i+1] == '\\' and s[i+2] == 'u':
                            hexs2 = s[i+3:i+7]
                            if len(hexs2) == 4 and all(ch in '0123456789abcdefABCDEF' for ch in hexs2):
                                code2 = int(hexs2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    # valid pair
                                    combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    chars.append(chr(combined))
                                    i += 6
                                    i += 1
                                    continue
                        # unpaired high surrogate
                        chars.append(chr(code))
                    elif 0xDC00 <= code <= 0xDFFF:
                        # unpaired low surrogate
                        chars.append(chr(code))
                    else:
                        chars.append(chr(code))
                else:
                    raise ValueError
                i += 1
            elif ord(c) < 0x20:
                raise ValueError
            else:
                chars.append(c)
                i += 1
        raise ValueError

    def parse_array():
        nonlocal i
        i += 1  # skip [
        skip_ws()
        arr = []
        if i < n and s[i] == ']':
            i += 1
            return ('ARR', arr)
        while True:
            val = parse_value()
            arr.append(val)
            skip_ws()
            if i >= n:
                raise ValueError
            if s[i] == ',':
                i += 1
                skip_ws()
                if i < n and s[i] == ']':
                    raise ValueError  # trailing comma
                continue
            elif s[i] == ']':
                i += 1
                return ('ARR', arr)
            else:
                raise ValueError

    def parse_object():
        nonlocal i
        i += 1  # skip {
        skip_ws()
        obj = {}
        if i < n and s[i] == '}':
            i += 1
            return ('OBJ', obj)
        while True:
            skip_ws()
            if i >= n or s[i] != '"':
                raise ValueError
            key = parse_string()[1]
            skip_ws()
            if i >= n or s[i] != ':':
                raise ValueError
            i += 1
            val = parse_value()
            obj[key] = val
            skip_ws()
            if i >= n:
                raise ValueError
            if s[i] == ',':
                i += 1
                skip_ws()
                if i < n and s[i] == '}':
                    raise ValueError  # trailing comma
                continue
            elif s[i] == '}':
                i += 1
                return ('OBJ', obj)
            else:
                raise ValueError

    try:
        skip_ws()
        if i >= n:
            fail()
        val = parse_value()
        skip_ws()
        if i != n:
            fail()
    except (ValueError, IndexError, RecursionError):
        fail()

    # Now serialize canonically
    def utf16_key(k):
        # compare by UTF-16 code units
        return k.encode('utf-16-be')

    def escape_string(s):
        out = []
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
        return '"' + ''.join(out) + '"'

    def serialize(val, indent):
        t = val[0]
        if t == 'OBJ':
            obj = val[1]
            if not obj:
                return '{}'
            keys = sorted(obj.keys(), key=utf16_key)
            lines = []
            for k in keys:
                v = obj[k]
                lines.append('  ' * (indent + 1) + escape_string(k) + ': ' + serialize(v, indent + 1))
            return '{\n' + ',\n'.join(lines) + '\n' + '  ' * indent + '}'
        elif t == 'ARR':
            arr = val[1]
            if not arr:
                return '[]'
            lines = []
            for v in arr:
                lines.append('  ' * (indent + 1) + serialize(v, indent + 1))
            return '[\n' + ',\n'.join(lines) + '\n' + '  ' * indent + ']'
        elif t == 'STR':
            return escape_string(val[1])
        elif t == 'NUM':
            return val[1]
        elif val is True:
            return 'true'
        elif val is False:
            return 'false'
        elif val is None:
            return 'null'
        else:
            raise ValueError

    result = serialize(val, 0)
    sys.stdout.write(result + '\n')

if __name__ == '__main__':
    main()
