import sys
import json
from json.decoder import scanstring

class Num:
    __slots__ = ("text",)
    def __init__(self, text):
        self.text = text

class Raw:
    __slots__ = ("text",)
    def __init__(self, text):
        self.text = text

class JParseError(Exception):
    pass

WS = " \t\r\n"

def parse_value(s, i):
    n = len(s)
    while i < n and s[i] in WS:
        i += 1
    if i >= n:
        raise JParseError()
    c = s[i]
    if c == '{':
        return parse_object(s, i)
    if c == '[':
        return parse_array(s, i)
    if c == '"':
        val, j = parse_string(s, i)
        return val, j
    if c == 't':
        if s.startswith("true", i):
            return Raw("true"), i + 4
        raise JParseError()
    if c == 'f':
        if s.startswith("false", i):
            return Raw("false"), i + 5
        raise JParseError()
    if c == 'n':
        if s.startswith("null", i):
            return Raw("null"), i + 4
        raise JParseError()
    if c == '-' or ('0' <= c <= '9'):
        return parse_number(s, i)
    raise JParseError()

def parse_number(s, i):
    n = len(s)
    start = i
    if i < n and s[i] == '-':
        i += 1
    if i >= n:
        raise JParseError()
    if s[i] == '0':
        i += 1
    elif '1' <= s[i] <= '9':
        i += 1
        while i < n and '0' <= s[i] <= '9':
            i += 1
    else:
        raise JParseError()
    if i < n and s[i] == '.':
        i += 1
        if i >= n or not ('0' <= s[i] <= '9'):
            raise JParseError()
        while i < n and '0' <= s[i] <= '9':
            i += 1
    if i < n and s[i] in 'eE':
        i += 1
        if i < n and s[i] in '+-':
            i += 1
        if i >= n or not ('0' <= s[i] <= '9'):
            raise JParseError()
        while i < n and '0' <= s[i] <= '9':
            i += 1
    return Num(s[start:i]), i

def parse_string(s, i):
    # s[i] == '"'
    n = len(s)
    j = i + 1
    out = []
    while True:
        if j >= n:
            raise JParseError()
        c = s[j]
        o = ord(c)
        if c == '"':
            j += 1
            break
        if c == '\\':
            j += 1
            if j >= n:
                raise JParseError()
            e = s[j]
            if e == '"':
                out.append('"'); j += 1
            elif e == '\\':
                out.append('\\'); j += 1
            elif e == '/':
                out.append('/'); j += 1
            elif e == 'b':
                out.append('\b'); j += 1
            elif e == 'f':
                out.append('\f'); j += 1
            elif e == 'n':
                out.append('\n'); j += 1
            elif e == 'r':
                out.append('\r'); j += 1
            elif e == 't':
                out.append('\t'); j += 1
            elif e == 'u':
                if j + 4 >= n:
                    raise JParseError()
                hx = s[j+1:j+5]
                for h in hx:
                    if h not in "0123456789abcdefABCDEF":
                        raise JParseError()
                cp = int(hx, 16)
                j += 5
                if 0xD800 <= cp <= 0xDBFF:
                    # try low surrogate
                    if j + 1 < n and s[j] == '\\' and s[j+1] == 'u':
                        if j + 5 < n:
                            hx2 = s[j+2:j+6]
                            ok = True
                            for h in hx2:
                                if h not in "0123456789abcdefABCDEF":
                                    ok = False
                                    break
                            if ok:
                                cp2 = int(hx2, 16)
                                if 0xDC00 <= cp2 <= 0xDFFF:
                                    code = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                    out.append(chr(code))
                                    j += 6
                                    continue
                    out.append(chr(cp))
                else:
                    out.append(chr(cp))
            else:
                raise JParseError()
        else:
            if o < 0x20:
                raise JParseError()
            out.append(c)
            j += 1
    return ''.join(out), j

def parse_object(s, i):
    # s[i] == '{'
    n = len(s)
    i += 1
    members = {}
    while i < n and s[i] in WS:
        i += 1
    if i < n and s[i] == '}':
        return members, i + 1
    while True:
        while i < n and s[i] in WS:
            i += 1
        if i >= n or s[i] != '"':
            raise JParseError()
        key, i = parse_string(s, i)
        while i < n and s[i] in WS:
            i += 1
        if i >= n or s[i] != ':':
            raise JParseError()
        i += 1
        val, i = parse_value(s, i)
        members[key] = val
        while i < n and s[i] in WS:
            i += 1
        if i >= n:
            raise JParseError()
        if s[i] == ',':
            i += 1
            continue
        if s[i] == '}':
            return members, i + 1
        raise JParseError()

def parse_array(s, i):
    # s[i] == '['
    n = len(s)
    i += 1
    items = []
    while i < n and s[i] in WS:
        i += 1
    if i < n and s[i] == ']':
        return items, i + 1
    while True:
        val, i = parse_value(s, i)
        items.append(val)
        while i < n and s[i] in WS:
            i += 1
        if i >= n:
            raise JParseError()
        if s[i] == ',':
            i += 1
            continue
        if s[i] == ']':
            return items, i + 1
        raise JParseError()

def parse(s):
    n = len(s)
    i = 0
    while i < n and s[i] in WS:
        i += 1
    if i >= n:
        raise JParseError()
    val, i = parse_value(s, i)
    while i < n and s[i] in WS:
        i += 1
    if i != n:
        raise JParseError()
    return val

def encode_string(st):
    out = ['"']
    for ch in st:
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

def utf16_key(k):
    # compare by UTF-16 code units
    res = []
    for ch in k:
        o = ord(ch)
        if o >= 0x10000:
            o -= 0x10000
            res.append(0xD800 + (o >> 10))
            res.append(0xDC00 + (o & 0x3FF))
        else:
            res.append(o)
    return res

def render(val, indent=0):
    pad = "  " * indent
    if isinstance(val, Raw):
        return val.text
    if isinstance(val, Num):
        return val.text
    if isinstance(val, str):
        return encode_string(val)
    if isinstance(val, list):
        if not val:
            return "[]"
        parts = ["["]
        for idx, item in enumerate(val):
            line = pad + "  " + render(item, indent + 1)
            if idx < len(val) - 1:
                line += ","
            parts.append(line)
        parts.append(pad + "]")
        return "\n".join(parts)
    if isinstance(val, dict):
        if not val:
            return "{}"
        keys = sorted(val.keys(), key=utf16_key)
        parts = ["{"]
        for idx, k in enumerate(keys):
            line = pad + "  " + encode_string(k) + ": " + render(val[k], indent + 1)
            if idx < len(keys) - 1:
                line += ","
            parts.append(line)
        parts.append(pad + "}")
        return "\n".join(parts)
    raise JParseError()

def canonicalize(text):
    try:
        val = parse(text)
    except JParseError:
        return "ERR"
    except Exception:
        return "ERR"
    try:
        return render(val)
    except Exception:
        return "ERR"

def selftest():
    # basic object example
    assert canonicalize('{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}') == '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}'
    # trailing comma invalid
    assert canonicalize('[1,]') == "ERR"
    # leading zero invalid
    assert canonicalize('01') == "ERR"
    # trailing dot invalid
    assert canonicalize('1.') == "ERR"
    # leading dot invalid
    assert canonicalize('.5') == "ERR"
    # unknown escape
    assert canonicalize('"\\x"') == "ERR"
    # raw control char in string
    assert canonicalize('"\x01"') == "ERR"
    # trailing garbage
    assert canonicalize('1 2') == "ERR"
    # empty input
    assert canonicalize('') == "ERR"
    # whitespace only
    assert canonicalize('   \n\t ') == "ERR"
    # duplicate keys last wins
    assert canonicalize('{"a":1,"a":2}') == '{\n  "a": 2\n}'
    # number text preserved
    assert canonicalize('1.50') == '1.50'
    assert canonicalize('1e5') == '1e5'
    assert canonicalize('-0') == '-0'
    # literals
    assert canonicalize('true') == 'true'
    assert canonicalize('false') == 'false'
    assert canonicalize('null') == 'null'
    # empty containers
    assert canonicalize('{}') == '{}'
    assert canonicalize('[]') == '[]'
    # string escapes re-encoding
    assert canonicalize('"\\/"') == '"/"'
    assert canonicalize('"\\u0041"') == '"A"'
    # surrogate pair
    assert canonicalize('"\\ud83d\\ude00"') == '"😀"'
    # unpaired surrogate becomes \u
    assert canonicalize('"\\ud800"') == '"\\ud800"'
    # other control char -> \u
    assert canonicalize('"\\u0001"') == '"\\u0001"'
    # newline tab cr escapes
    assert canonicalize('"\\n\\t\\r"') == '"\\n\\t\\r"'
    # sort by UTF-16 code units: U+1F600 (surrogate pair) vs U+FFFF
    # U+FFFF is 0xFFFF, surrogate pair starts 0xD83D, so surrogate pair sorts first
    out = canonicalize('{"\\uffff":1,"\\ud83d\\ude00":2}')
    assert out == '{\n  "😀": 2,\n  "\\uffff": 1\n}'
    # nested indentation
    out = canonicalize('[[1]]')
    assert out == '[\n  [\n    1\n  ]\n]'
    # whitespace around value
    assert canonicalize(' \n\t{"a":1} \r\n') == '{\n  "a": 1\n}'
    # invalid: missing value
    assert canonicalize('{"a":}') == "ERR"
    # invalid: unterminated string
    assert canonicalize('"abc') == "ERR"
    # invalid: lone minus
    assert canonicalize('-') == "ERR"
    # invalid: plus sign
    assert canonicalize('+1') == "ERR"
    # invalid: capital True
    assert canonicalize('True') == "ERR"
    # object key must be string
    assert canonicalize('{1:2}') == "ERR"
    # exponent forms
    assert canonicalize('1E+2') == '1E+2'
    assert canonicalize('-1.2e-3') == '-1.2e-3'
    # invalid exponent
    assert canonicalize('1e') == "ERR"
    assert canonicalize('1e+') == "ERR"

def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write("ERR\n")
        return
    result = canonicalize(text)
    sys.stdout.write(result + "\n")

if __name__ == "__main__":
    main()
