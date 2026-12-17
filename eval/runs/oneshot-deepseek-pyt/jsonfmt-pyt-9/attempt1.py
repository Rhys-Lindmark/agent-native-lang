import sys
import json
from json.decoder import scanstring

class ParseError(Exception):
    pass

def parse_value(s, i):
    n = len(s)
    # skip whitespace
    while i < n and s[i] in ' \t\r\n':
        i += 1
    if i >= n:
        raise ParseError()
    c = s[i]
    if c == '{':
        return parse_object(s, i)
    elif c == '[':
        return parse_array(s, i)
    elif c == '"':
        val, i = parse_string(s, i)
        return ('str', val), i
    elif c == 't':
        if s[i:i+4] == 'true':
            return ('lit', 'true'), i+4
        raise ParseError()
    elif c == 'f':
        if s[i:i+5] == 'false':
            return ('lit', 'false'), i+5
        raise ParseError()
    elif c == 'n':
        if s[i:i+4] == 'null':
            return ('lit', 'null'), i+4
        raise ParseError()
    elif c == '-' or ('0' <= c <= '9'):
        return parse_number(s, i)
    else:
        raise ParseError()

def parse_number(s, i):
    n = len(s)
    start = i
    if i < n and s[i] == '-':
        i += 1
    if i >= n:
        raise ParseError()
    if s[i] == '0':
        i += 1
    elif '1' <= s[i] <= '9':
        i += 1
        while i < n and '0' <= s[i] <= '9':
            i += 1
    else:
        raise ParseError()
    if i < n and s[i] == '.':
        i += 1
        if i >= n or not ('0' <= s[i] <= '9'):
            raise ParseError()
        while i < n and '0' <= s[i] <= '9':
            i += 1
    if i < n and s[i] in 'eE':
        i += 1
        if i < n and s[i] in '+-':
            i += 1
        if i >= n or not ('0' <= s[i] <= '9'):
            raise ParseError()
        while i < n and '0' <= s[i] <= '9':
            i += 1
    return ('num', s[start:i]), i

def parse_string(s, i):
    # i points at opening quote
    n = len(s)
    i += 1
    out = []
    while True:
        if i >= n:
            raise ParseError()
        c = s[i]
        if c == '"':
            return ''.join(out), i+1
        elif c == '\\':
            i += 1
            if i >= n:
                raise ParseError()
            e = s[i]
            if e in '"\\/':
                out.append(e)
                i += 1
            elif e == 'b':
                out.append('\b'); i += 1
            elif e == 'f':
                out.append('\f'); i += 1
            elif e == 'n':
                out.append('\n'); i += 1
            elif e == 'r':
                out.append('\r'); i += 1
            elif e == 't':
                out.append('\t'); i += 1
            elif e == 'u':
                if i + 4 >= n:
                    raise ParseError()
                hexs = s[i+1:i+5]
                for ch in hexs:
                    if not (('0' <= ch <= '9') or ('a' <= ch <= 'f') or ('A' <= ch <= 'F')):
                        raise ParseError()
                cp = int(hexs, 16)
                i += 5
                if 0xD800 <= cp <= 0xDBFF:
                    # high surrogate, look for low
                    if i + 5 < n and s[i] == '\\' and s[i+1] == 'u':
                        hexs2 = s[i+2:i+6]
                        ok = True
                        for ch in hexs2:
                            if not (('0' <= ch <= '9') or ('a' <= ch <= 'f') or ('A' <= ch <= 'F')):
                                ok = False; break
                        if ok:
                            cp2 = int(hexs2, 16)
                            if 0xDC00 <= cp2 <= 0xDFFF:
                                combined = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
                                out.append(chr(combined))
                                i += 6
                                continue
                    # unpaired high surrogate: keep as surrogate code point
                    out.append(chr(cp))
                elif 0xDC00 <= cp <= 0xDFFF:
                    # unpaired low surrogate
                    out.append(chr(cp))
                else:
                    out.append(chr(cp))
            else:
                raise ParseError()
        else:
            if ord(c) < 0x20:
                raise ParseError()
            out.append(c)
            i += 1

def parse_object(s, i):
    n = len(s)
    i += 1  # skip {
    members = {}
    # skip ws
    while i < n and s[i] in ' \t\r\n':
        i += 1
    if i < n and s[i] == '}':
        return ('obj', members), i+1
    while True:
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i >= n or s[i] != '"':
            raise ParseError()
        key, i = parse_string(s, i)
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i >= n or s[i] != ':':
            raise ParseError()
        i += 1
        val, i = parse_value(s, i)
        members[key] = val
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i >= n:
            raise ParseError()
        if s[i] == ',':
            i += 1
            continue
        elif s[i] == '}':
            return ('obj', members), i+1
        else:
            raise ParseError()

def parse_array(s, i):
    n = len(s)
    i += 1  # skip [
    items = []
    while i < n and s[i] in ' \t\r\n':
        i += 1
    if i < n and s[i] == ']':
        return ('arr', items), i+1
    while True:
        val, i = parse_value(s, i)
        items.append(val)
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i >= n:
            raise ParseError()
        if s[i] == ',':
            i += 1
            continue
        elif s[i] == ']':
            return ('arr', items), i+1
        else:
            raise ParseError()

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

def format_value(v, indent):
    kind = v[0]
    if kind == 'lit':
        return v[1]
    if kind == 'num':
        return v[1]
    if kind == 'str':
        return escape_string(v[1])
    if kind == 'obj':
        members = v[1]
        if not members:
            return '{}'
        keys = sorted(members.keys(), key=utf16_key)
        lines = ['{']
        for idx, k in enumerate(keys):
            line = '  ' * (indent + 1) + escape_string(k) + ': ' + format_value(members[k], indent + 1)
            if idx < len(keys) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + '}')
        return '\n'.join(lines)
    if kind == 'arr':
        items = v[1]
        if not items:
            return '[]'
        lines = ['[']
        for idx, item in enumerate(items):
            line = '  ' * (indent + 1) + format_value(item, indent + 1)
            if idx < len(items) - 1:
                line += ','
            lines.append(line)
        lines.append('  ' * indent + ']')
        return '\n'.join(lines)
    raise ParseError()

def canonical(text):
    try:
        val, i = parse_value(text, 0)
        n = len(text)
        while i < n and text[i] in ' \t\r\n':
            i += 1
        if i != n:
            return 'ERR'
        return format_value(val, 0) + '\n'
    except (ParseError, RecursionError):
        return 'ERR'

def selftest():
    # basic example
    assert canonical('{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}') == '{\n  "a": "xé\\n",\n  "b": [\n    1,\n    2.50,\n    {}\n  ]\n}\n'
    # trailing comma invalid
    assert canonical('[1,]') == 'ERR'
    # empty input
    assert canonical('') == 'ERR'
    # whitespace only
    assert canonical('   \n\t ') == 'ERR'
    # trailing garbage
    assert canonical('1 2') == 'ERR'
    assert canonical('nullx') == 'ERR'
    # leading zero invalid
    assert canonical('01') == 'ERR'
    assert canonical('1.') == 'ERR'
    assert canonical('.5') == 'ERR'
    # valid numbers preserved
    assert canonical('1.50') == '1.50\n'
    assert canonical('1e5') == '1e5\n'
    assert canonical('-0') == '-0\n'
    assert canonical('-0.0e-0') == '-0.0e-0\n'
    # literals
    assert canonical('true') == 'true\n'
    assert canonical('false') == 'false\n'
    assert canonical('null') == 'null\n'
    # empty containers
    assert canonical('{}') == '{}\n'
    assert canonical('[]') == '[]\n'
    # duplicate keys last wins
    assert canonical('{"a":1,"a":2}') == '{\n  "a": 2\n}\n'
    # string escapes
    assert canonical('"\\/"') == '"/"\n'
    assert canonical('"\\u0041"') == '"A"\n'
    assert canonical('"\\u00e9"') == '"é"\n'
    # surrogate pair
    assert canonical('"\\ud83d\\ude00"') == '"😀"\n'
    # unpaired surrogate -> escaped
    assert canonical('"\\ud83d"') == '"\\ud83d"\n'
    assert canonical('"\\ude00"') == '"\\ude00"\n'
    # control char escaped
    assert canonical('"\\u0001"') == '"\\u0001"\n'
    assert canonical('"\\u001f"') == '"\\u001f"\n'
    # raw control char in string invalid
    assert canonical('"a\nb"') == 'ERR'
    assert canonical('"a\x01b"') == 'ERR'
    # unknown escape invalid
    assert canonical('"\\x"') == 'ERR'
    # newline/tab/cr escapes
    assert canonical('"\\n\\t\\r"') == '"\\n\\t\\r"\n'
    # nesting and sorting
    assert canonical('{"b":1,"a":{"d":2,"c":3}}') == '{\n  "a": {\n    "c": 3,\n    "d": 2\n  },\n  "b": 1\n}\n'
    # array of arrays
    assert canonical('[[1],[2]]') == '[\n  [\n    1\n  ],\n  [\n    2\n  ]\n]\n'
    # sorting by UTF-16 code units: 'Z' (0x5A) before 'a' (0x61), and astral vs BMP
    # U+FFFF (0xFFFF) vs U+10000 (surrogates D800 DC00). UTF-16: FFFF < D800DC00
    assert canonical('{"\\ud800\\udc00":1,"\\uffff":2}') == '{\n  "\\uffff": 2,\n  "𐀀": 1\n}\n'
    # keys with escapes
    assert canonical('{"\\u0041":1}') == '{\n  "A": 1\n}\n'
    # whitespace around
    assert canonical('  \n {"a": 1} \t\r\n') == '{\n  "a": 1\n}\n'
    # number edge cases valid
    assert canonical('-1') == '-1\n'
    assert canonical('0') == '0\n'
    assert canonical('1E+10') == '1E+10\n'
    assert canonical('1e-10') == '1e-10\n'
    # invalid number forms
    assert canonical('1e') == 'ERR'
    assert canonical('1e+') == 'ERR'
    assert canonical('+1') == 'ERR'
    assert canonical('--1') == 'ERR'
    assert canonical('1..2') == 'ERR'
    # object missing colon
    assert canonical('{"a" 1}') == 'ERR'
    # object trailing comma
    assert canonical('{"a":1,}') == 'ERR'
    # empty key
    assert canonical('{"":1}') == '{\n  "": 1\n}\n'
    # nested empty
    assert canonical('{"a":[],"b":{}}') == '{\n  "a": [],\n  "b": {}\n}\n'
    # array trailing comma
    assert canonical('[,]') == 'ERR'
    assert canonical('[,1]') == 'ERR'
    # deep-ish
    assert canonical('[[[[1]]]]') == '[\n  [\n    [\n      [\n        1\n      ]\n    ]\n  ]\n]\n'

def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write('ERR\n')
        return
    result = canonical(text)
    sys.stdout.write(result)

if __name__ == '__main__':
    main()
