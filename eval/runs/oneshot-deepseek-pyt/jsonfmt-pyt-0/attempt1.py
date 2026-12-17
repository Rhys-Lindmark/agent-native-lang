import sys
import json
import re

def _utf16_key(s):
    # Sort by UTF-16 code units
    units = []
    for ch in s:
        cp = ord(ch)
        if cp <= 0xFFFF:
            units.append(cp)
        else:
            cp -= 0x10000
            units.append(0xD800 + (cp >> 10))
            units.append(0xDC00 + (cp & 0x3FF))
    return units

def _parse_string(s, i):
    # s[i] == '"'
    i += 1
    out = []
    n = len(s)
    while i < n:
        c = s[i]
        if c == '"':
            return ''.join(out), i + 1
        if c == '\\':
            i += 1
            if i >= n:
                raise ValueError("bad escape")
            e = s[i]
            if e == '"': out.append('"'); i += 1
            elif e == '\\': out.append('\\'); i += 1
            elif e == '/': out.append('/'); i += 1
            elif e == 'b': out.append('\b'); i += 1
            elif e == 'f': out.append('\f'); i += 1
            elif e == 'n': out.append('\n'); i += 1
            elif e == 'r': out.append('\r'); i += 1
            elif e == 't': out.append('\t'); i += 1
            elif e == 'u':
                if i + 4 >= n:
                    raise ValueError("bad unicode escape")
                hexs = s[i+1:i+5]
                if not re.fullmatch(r'[0-9a-fA-F]{4}', hexs):
                    raise ValueError("bad unicode escape")
                cp = int(hexs, 16)
                i += 5
                # check surrogate pair
                if 0xD800 <= cp <= 0xDBFF:
                    if i + 1 < n and s[i] == '\\' and s[i+1] == 'u':
                        if i + 5 < n:
                            hexs2 = s[i+2:i+6]
                            if re.fullmatch(r'[0-9a-fA-F]{4}', hexs2):
                                cp2 = int(hexs2, 16)
                                if 0xDC00 <= cp2 <= 0xDFFF:
                                    combined = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                    out.append(chr(combined))
                                    i += 6
                                    continue
                    # unpaired surrogate -> keep as-is (will be escaped later)
                    out.append(chr(cp))
                elif 0xDC00 <= cp <= 0xDFFF:
                    out.append(chr(cp))
                else:
                    out.append(chr(cp))
            else:
                raise ValueError("bad escape")
        elif ord(c) < 0x20:
            raise ValueError("raw control char")
        else:
            out.append(c)
            i += 1
    raise ValueError("unterminated string")

def _parse_number(s, i):
    n = len(s)
    start = i
    if i < n and s[i] == '-':
        i += 1
    if i >= n or not s[i].isdigit():
        raise ValueError("bad number")
    if s[i] == '0':
        i += 1
    else:
        while i < n and s[i].isdigit():
            i += 1
    if i < n and s[i] == '.':
        i += 1
        if i >= n or not s[i].isdigit():
            raise ValueError("bad number")
        while i < n and s[i].isdigit():
            i += 1
    if i < n and s[i] in 'eE':
        i += 1
        if i < n and s[i] in '+-':
            i += 1
        if i >= n or not s[i].isdigit():
            raise ValueError("bad number")
        while i < n and s[i].isdigit():
            i += 1
    return s[start:i], i

def _parse_value(s, i):
    n = len(s)
    if i >= n:
        raise ValueError("unexpected end")
    c = s[i]
    if c == '{':
        i += 1
        obj = {}
        # skip ws
        while i < n and s[i] in ' \t\r\n': i += 1
        if i < n and s[i] == '}':
            return ('obj', obj), i + 1
        while True:
            while i < n and s[i] in ' \t\r\n': i += 1
            if i >= n or s[i] != '"':
                raise ValueError("expected key")
            key, i = _parse_string(s, i)
            while i < n and s[i] in ' \t\r\n': i += 1
            if i >= n or s[i] != ':':
                raise ValueError("expected colon")
            i += 1
            while i < n and s[i] in ' \t\r\n': i += 1
            val, i = _parse_value(s, i)
            obj[key] = val
            while i < n and s[i] in ' \t\r\n': i += 1
            if i < n and s[i] == ',':
                i += 1
                continue
            elif i < n and s[i] == '}':
                return ('obj', obj), i + 1
            else:
                raise ValueError("expected , or }")
    elif c == '[':
        i += 1
        arr = []
        while i < n and s[i] in ' \t\r\n': i += 1
        if i < n and s[i] == ']':
            return ('arr', arr), i + 1
        while True:
            while i < n and s[i] in ' \t\r\n': i += 1
            val, i = _parse_value(s, i)
            arr.append(val)
            while i < n and s[i] in ' \t\r\n': i += 1
            if i < n and s[i] == ',':
                i += 1
                continue
            elif i < n and s[i] == ']':
                return ('arr', arr), i + 1
            else:
                raise ValueError("expected , or ]")
    elif c == '"':
        sval, i = _parse_string(s, i)
        return ('str', sval), i
    elif c == 't':
        if s[i:i+4] == 'true':
            return ('lit', 'true'), i + 4
        raise ValueError("bad literal")
    elif c == 'f':
        if s[i:i+5] == 'false':
            return ('lit', 'false'), i + 5
        raise ValueError("bad literal")
    elif c == 'n':
        if s[i:i+4] == 'null':
            return ('lit', 'null'), i + 4
        raise ValueError("bad literal")
    elif c == '-' or c.isdigit():
        text, i = _parse_number(s, i)
        return ('num', text), i
    else:
        raise ValueError("unexpected char")

def _encode_string(s):
    out = ['"']
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        cp = ord(c)
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\t': out.append('\\t')
        elif c == '\r': out.append('\\r')
        elif cp < 0x20:
            out.append('\\u%04x' % cp)
        elif 0xD800 <= cp <= 0xDFFF:
            out.append('\\u%04x' % cp)
        else:
            out.append(c)
        i += 1
    out.append('"')
    return ''.join(out)

def _render(val, indent):
    kind = val[0]
    if kind == 'obj':
        obj = val[1]
        if not obj:
            return '{}'
        keys = sorted(obj.keys(), key=_utf16_key)
        lines = []
        for k in keys:
            v = obj[k]
            vstr = _render(v, indent + 1)
            lines.append('  ' * (indent + 1) + _encode_string(k) + ': ' + vstr)
        return '{\n' + ',\n'.join(lines) + '\n' + '  ' * indent + '}'
    elif kind == 'arr':
        arr = val[1]
        if not arr:
            return '[]'
        lines = []
        for v in arr:
            vstr = _render(v, indent + 1)
            lines.append('  ' * (indent + 1) + vstr)
        return '[\n' + ',\n'.join(lines) + '\n' + '  ' * indent + ']'
    elif kind == 'str':
        return _encode_string(val[1])
    elif kind == 'num':
        return val[1]
    elif kind == 'lit':
        return val[1]
    raise ValueError("bad value")

def canonicalize(text):
    # strip surrounding whitespace
    i = 0
    n = len(text)
    while i < n and text[i] in ' \t\r\n': i += 1
    j = n
    while j > i and text[j-1] in ' \t\r\n': j -= 1
    if i == j:
        raise ValueError("empty")
    val, pos = _parse_value(text, i)
    if pos != j:
        raise ValueError("trailing garbage")
    return _render(val, 0)

def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write("ERR\n")
        return
    try:
        out = canonicalize(text)
    except Exception:
        sys.stdout.write("ERR\n")
        return
    sys.stdout.write(out + "\n")

def selftest():
    # Example 1
    inp = '{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}'
    exp = '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}'
    assert canonicalize(inp) == exp
    # Invalid trailing comma
    try:
        canonicalize('[1,]'); assert False
    except Exception:
        pass
    # Empty
    try:
        canonicalize(''); assert False
    except Exception:
        pass
    # Leading zero
    try:
        canonicalize('01'); assert False
    except Exception:
        pass
    # 1.
    try:
        canonicalize('1.'); assert False
    except Exception:
        pass
    # .5
    try:
        canonicalize('.5'); assert False
    except Exception:
        pass
    # Trailing garbage
    try:
        canonicalize('1 2'); assert False
    except Exception:
        pass
    # Duplicate key
    assert canonicalize('{"a":1,"a":2}') == '{\n  "a": 2\n}'
    # Number text preserved
    assert canonicalize('1.50') == '1.50'
    assert canonicalize('1e5') == '1e5'
    assert canonicalize('-0') == '-0'
    # Empty containers
    assert canonicalize('{}') == '{}'
    assert canonicalize('[]') == '[]'
    # String escapes
    assert canonicalize('"\\u00e9"') == '"é"'
    assert canonicalize('"\\/"') == '"/"'
    assert canonicalize('"\\u0000"') == '"\\u0000"'
    assert canonicalize('"\\u001f"') == '"\\u001f"'
    # Surrogate pair
    assert canonicalize('"\\ud83d\\ude00"') == '"😀"'
    # Unpaired surrogate
    assert canonicalize('"\\ud800"') == '"\\ud800"'
    # UTF-16 sort
    # U+10000 sorts after U+FFFF in UTF-16 (surrogate D800 < FFFF)
    # but U+E000 (E000) > D800. Actually compare: U+10000 -> D800 DC00, U+FFFF -> FFFF
    # So U+FFFF < U+10000. And U+E000 < U+FFFF.
    # Test: keys "\uffff" and "\ud800\udc00" (U+10000)
    out = canonicalize('{"\\ud800\\udc00":1,"\\uffff":2}')
    assert out == '{\n  "\\uffff": 2,\n  "𐀀": 1\n}'
    # Raw control char in string invalid
    try:
        canonicalize('"a\x01b"'); assert False
    except Exception:
        pass
    # Whitespace surrounding
    assert canonicalize('  \n\t 1 \r\n ') == '1'
    # Nested indent
    assert canonicalize('[[]]') == '[\n  []\n]'
    # Key sorting with UTF-16
    assert canonicalize('{"b":1,"a":2}') == '{\n  "a": 2,\n  "b": 1\n}'

if __name__ == "__main__":
    main()
