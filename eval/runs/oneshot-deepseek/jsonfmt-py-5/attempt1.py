import sys
import json
import re

def parse_json(s):
    # We'll implement a strict JSON parser.
    # Using json module with strict settings, but we need to preserve number text.
    # Approach: custom parser that returns a tree with raw number text.
    pos = 0
    n = len(s)
    
    def skip_ws():
        nonlocal pos
        while pos < n and s[pos] in ' \t\r\n':
            pos += 1
    
    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= n:
            raise ValueError("Unexpected end")
        c = s[pos]
        if c == '{':
            return parse_object()
        elif c == '[':
            return parse_array()
        elif c == '"':
            return ('string', parse_string())
        elif c == 't':
            if s[pos:pos+4] == 'true':
                pos += 4
                return ('literal', 'true')
            raise ValueError("Invalid literal")
        elif c == 'f':
            if s[pos:pos+5] == 'false':
                pos += 5
                return ('literal', 'false')
            raise ValueError("Invalid literal")
        elif c == 'n':
            if s[pos:pos+4] == 'null':
                pos += 4
                return ('literal', 'null')
            raise ValueError("Invalid literal")
        elif c == '-' or c.isdigit():
            return ('number', parse_number())
        else:
            raise ValueError("Unexpected character")
    
    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and s[pos] == '-':
            pos += 1
        # int part
        if pos >= n or not s[pos].isdigit():
            raise ValueError("Invalid number")
        if s[pos] == '0':
            pos += 1
        else:
            while pos < n and s[pos].isdigit():
                pos += 1
        # frac
        if pos < n and s[pos] == '.':
            pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ValueError("Invalid number")
            while pos < n and s[pos].isdigit():
                pos += 1
        # exp
        if pos < n and s[pos] in 'eE':
            pos += 1
            if pos < n and s[pos] in '+-':
                pos += 1
            if pos >= n or not s[pos].isdigit():
                raise ValueError("Invalid number")
            while pos < n and s[pos].isdigit():
                pos += 1
        return s[start:pos]
    
    def parse_string():
        nonlocal pos
        # s[pos] == '"'
        pos += 1
        result = []
        while pos < n:
            c = s[pos]
            if c == '"':
                pos += 1
                return ''.join(result)
            elif c == '\\':
                pos += 1
                if pos >= n:
                    raise ValueError("Bad escape")
                e = s[pos]
                pos += 1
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
                    if pos + 4 > n:
                        raise ValueError("Bad unicode escape")
                    hexs = s[pos:pos+4]
                    if not all(ch in '0123456789abcdefABCDEF' for ch in hexs):
                        raise ValueError("Bad unicode escape")
                    code = int(hexs, 16)
                    pos += 4
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate, need low surrogate
                        if pos + 6 <= n and s[pos] == '\\' and s[pos+1] == 'u':
                            hexs2 = s[pos+2:pos+6]
                            if all(ch in '0123456789abcdefABCDEF' for ch in hexs2):
                                code2 = int(hexs2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    pos += 6
                                    combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    result.append(chr(combined))
                                    continue
                        # unpaired high surrogate
                        result.append(chr(code))
                    elif 0xDC00 <= code <= 0xDFFF:
                        # unpaired low surrogate
                        result.append(chr(code))
                    else:
                        result.append(chr(code))
                else:
                    raise ValueError("Bad escape")
            elif ord(c) < 0x20:
                raise ValueError("Raw control character")
            else:
                result.append(c)
                pos += 1
        raise ValueError("Unterminated string")
    
    def parse_object():
        nonlocal pos
        pos += 1  # skip {
        members = {}
        skip_ws()
        if pos < n and s[pos] == '}':
            pos += 1
            return ('object', members)
        while True:
            skip_ws()
            if pos >= n or s[pos] != '"':
                raise ValueError("Expected key")
            key = parse_string()
            skip_ws()
            if pos >= n or s[pos] != ':':
                raise ValueError("Expected colon")
            pos += 1
            val = parse_value()
            members[key] = val
            skip_ws()
            if pos >= n:
                raise ValueError("Unterminated object")
            if s[pos] == ',':
                pos += 1
                continue
            elif s[pos] == '}':
                pos += 1
                return ('object', members)
            else:
                raise ValueError("Expected , or }")
    
    def parse_array():
        nonlocal pos
        pos += 1  # skip [
        elements = []
        skip_ws()
        if pos < n and s[pos] == ']':
            pos += 1
            return ('array', elements)
        while True:
            val = parse_value()
            elements.append(val)
            skip_ws()
            if pos >= n:
                raise ValueError("Unterminated array")
            if s[pos] == ',':
                pos += 1
                continue
            elif s[pos] == ']':
                pos += 1
                return ('array', elements)
            else:
                raise ValueError("Expected , or ]")
    
    try:
        skip_ws()
        if pos >= n:
            return None  # empty input -> ERR
        val = parse_value()
        skip_ws()
        if pos != n:
            return None  # trailing garbage
        return val
    except (ValueError, IndexError, RecursionError):
        return None

def escape_string(s):
    result = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            result.append('\\"')
        elif ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        elif ch == '\t':
            result.append('\\t')
        elif ch == '\r':
            result.append('\\r')
        elif o < 0x20 or (0xD800 <= o <= 0xDFFF):
            result.append('\\u%04x' % o)
        else:
            result.append(ch)
    return '"' + ''.join(result) + '"'

def sort_key_utf16(k):
    # Compare by UTF-16 code units
    # Encode to UTF-16 code units
    units = []
    for ch in k:
        o = ord(ch)
        if o > 0xFFFF:
            o -= 0x10000
            units.append(0xD800 + (o >> 10))
            units.append(0xDC00 + (o & 0x3FF))
        else:
            units.append(o)
    return units

def format_value(val, indent, out):
    kind = val[0]
    if kind == 'object':
        members = val[1]
        if not members:
            out.append('{}')
            return
        out.append('{\n')
        keys = sorted(members.keys(), key=sort_key_utf16)
        for i, k in enumerate(keys):
            out.append(' ' * (indent + 2))
            out.append(escape_string(k))
            out.append(': ')
            format_value(members[k], indent + 2, out)
            if i != len(keys) - 1:
                out.append(',')
            out.append('\n')
        out.append(' ' * indent)
        out.append('}')
    elif kind == 'array':
        elements = val[1]
        if not elements:
            out.append('[]')
            return
        out.append('[\n')
        for i, e in enumerate(elements):
            out.append(' ' * (indent + 2))
            format_value(e, indent + 2, out)
            if i != len(elements) - 1:
                out.append(',')
            out.append('\n')
        out.append(' ' * indent)
        out.append(']')
    elif kind == 'string':
        out.append(escape_string(val[1]))
    elif kind == 'number':
        out.append(val[1])
    elif kind == 'literal':
        out.append(val[1])

def main():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        sys.stdout.write('ERR\n')
        return
    val = parse_json(text)
    if val is None:
        sys.stdout.write('ERR\n')
        return
    out = []
    format_value(val, 0, out)
    out.append('\n')
    sys.stdout.write(''.join(out))

if __name__ == '__main__':
    main()
