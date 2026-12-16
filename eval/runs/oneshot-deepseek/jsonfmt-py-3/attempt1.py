import sys
import json

def parse_json(s):
    # Strict JSON parser using Python's json with strict settings
    # Python's json module is already strict about trailing commas, leading zeros, etc.
    # But we need to ensure it's exactly one value with optional whitespace.
    # json.loads with strict=True (default) rejects control chars in strings.
    # It rejects trailing commas, leading zeros, etc.
    # However, json.loads accepts NaN, Infinity by default? Actually parse_constant.
    # We should reject those. Use parse_constant to raise error.
    def bad_constant(x):
        raise ValueError("bad constant")
    try:
        # json.loads accepts leading/trailing whitespace by default.
        # It rejects trailing garbage? Yes, it raises JSONDecodeError if extra data.
        # Empty input raises.
        val = json.loads(s, parse_constant=bad_constant)
        return val
    except Exception:
        return None

def has_unpaired_surrogate(s):
    # Check if string contains unpaired surrogates
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if 0xD800 <= ord(c) <= 0xDBFF:
            # high surrogate, need low surrogate next
            if i + 1 < n and 0xDC00 <= ord(s[i+1]) <= 0xDFFF:
                i += 2
                continue
            else:
                return True
        elif 0xDC00 <= ord(c) <= 0xDFFF:
            # low surrogate without preceding high
            return True
        else:
            i += 1
    return False

def encode_string(s):
    out = ['"']
    for c in s:
        o = ord(c)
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
        elif o < 0x20:
            out.append('\\u%04x' % o)
        elif 0xD800 <= o <= 0xDFFF:
            # unpaired surrogate (paired ones should have been combined by json)
            out.append('\\u%04x' % o)
        else:
            out.append(c)
    out.append('"')
    return ''.join(out)

def format_value(val, indent, out):
    # out is list of lines
    pad = '  ' * indent
    if val is None:
        out.append(pad + 'null')
    elif val is True:
        out.append(pad + 'true')
    elif val is False:
        out.append(pad + 'false')
    elif isinstance(val, str):
        out.append(pad + encode_string(val))
    elif isinstance(val, (int, float)):
        # We need original text. Problem: json.loads converts to int/float losing original.
        # We need to preserve original number text. So we can't use json.loads directly for numbers.
        pass
    elif isinstance(val, list):
        if not val:
            out.append(pad + '[]')
        else:
            out.append(pad + '[')
            for i, item in enumerate(val):
                format_value(item, indent + 1, out)
                if i < len(val) - 1:
                    out[-1] += ','
            out.append(pad + ']')
    elif isinstance(val, dict):
        if not val:
            out.append(pad + '{}')
        else:
            out.append(pad + '{')
            keys = sorted(val.keys(), key=lambda k: k.encode('utf-16-be'))
            for i, k in enumerate(keys):
                # We need to format key and value on same line
                # Format value separately then merge
                sub = []
                format_value(val[k], indent + 1, sub)
                # sub[0] starts with pad for indent+1
                # We want: pad + '  ' + key + ': ' + value_without_leading_pad
                key_str = encode_string(k)
                # value part: remove leading pad (which is '  '*(indent+1))
                value_line = sub[0][len('  '*(indent+1)):]
                line = pad + '  ' + key_str + ': ' + value_line
                if len(sub) > 1:
                    # multi-line value
                    out.append(line)
                    out.extend(sub[1:])
                else:
                    out.append(line)
                if i < len(keys) - 1:
                    out[-1] += ','
            out.append(pad + '}')

# The problem: we need original number text. So we must write our own parser that preserves number text.
# Let's write a custom JSON parser.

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
            raise ValueError("trailing garbage")
        return val
    
    def parse_value(self):
        if self.i >= self.n:
            raise ValueError("unexpected end")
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
                return True
            raise ValueError("bad literal")
        elif c == 'f':
            if self.s[self.i:self.i+5] == 'false':
                self.i += 5
                return False
            raise ValueError("bad literal")
        elif c == 'n':
            if self.s[self.i:self.i+4] == 'null':
                self.i += 4
                return None
            raise ValueError("bad literal")
        elif c == '-' or c.isdigit():
            return self.parse_number()
        else:
            raise ValueError("unexpected char")
    
    def parse_number(self):
        start = self.i
        if self.i < self.n and self.s[self.i] == '-':
            self.i += 1
        # integer part
        if self.i >= self.n:
            raise ValueError("bad number")
        if self.s[self.i] == '0':
            self.i += 1
        elif self.s[self.i].isdigit() and self.s[self.i] != '0':
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        else:
            raise ValueError("bad number")
        # fraction
        if self.i < self.n and self.s[self.i] == '.':
            self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise ValueError("bad number")
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        # exponent
        if self.i < self.n and self.s[self.i] in 'eE':
            self.i += 1
            if self.i < self.n and self.s[self.i] in '+-':
                self.i += 1
            if self.i >= self.n or not self.s[self.i].isdigit():
                raise ValueError("bad number")
            while self.i < self.n and self.s[self.i].isdigit():
                self.i += 1
        return ('number', self.s[start:self.i])
    
    def parse_string(self):
        if self.s[self.i] != '"':
            raise ValueError("expected string")
        self.i += 1
        result = []
        while True:
            if self.i >= self.n:
                raise ValueError("unterminated string")
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                break
            elif c == '\\':
                self.i += 1
                if self.i >= self.n:
                    raise ValueError("bad escape")
                e = self.s[self.i]
                self.i += 1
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
                    if self.i + 4 > self.n:
                        raise ValueError("bad unicode escape")
                    hexs = self.s[self.i:self.i+4]
                    if not all(ch in '0123456789abcdefABCDEF' for ch in hexs):
                        raise ValueError("bad unicode escape")
                    code = int(hexs, 16)
                    self.i += 4
                    if 0xD800 <= code <= 0xDBFF:
                        # high surrogate, check for low
                        if self.i + 6 <= self.n and self.s[self.i:self.i+2] == '\\u':
                            hexs2 = self.s[self.i+2:self.i+6]
                            if all(ch in '0123456789abcdefABCDEF' for ch in hexs2):
                                code2 = int(hexs2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    self.i += 6
                                    # combine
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
                    raise ValueError("bad escape")
            else:
                o = ord(c)
                if o < 0x20:
                    raise ValueError("control char in string")
                result.append(c)
                self.i += 1
        return ''.join(result)
    
    def parse_object(self):
        self.i += 1  # skip {
        obj = {}
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == '}':
            self.i += 1
            return obj
        while True:
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != '"':
                raise ValueError("expected key")
            key = self.parse_string()
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ':':
                raise ValueError("expected colon")
            self.i += 1
            self.skip_ws()
            val = self.parse_value()
            obj[key] = val
            self.skip_ws()
            if self.i >= self.n:
                raise ValueError("unterminated object")
            if self.s[self.i] == ',':
                self.i += 1
                continue
            elif self.s[self.i] == '}':
                self.i += 1
                break
            else:
                raise ValueError("expected , or }")
        return obj
    
    def parse_array(self):
        self.i += 1  # skip [
        arr = []
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == ']':
            self.i += 1
            return arr
        while True:
            self.skip_ws()
            val = self.parse_value()
            arr.append(val)
            self.skip_ws()
            if self.i >= self.n:
                raise ValueError("unterminated array")
            if self.s[self.i] == ',':
                self.i += 1
                continue
            elif self.s[self.i] == ']':
                self.i += 1
                break
            else:
                raise ValueError("expected , or ]")
        return arr

def format_value2(val, indent, out):
    pad = '  ' * indent
    if val is None:
        out.append(pad + 'null')
    elif val is True:
        out.append(pad + 'true')
    elif val is False:
        out.append(pad + 'false')
    elif isinstance(val, tuple) and len(val) == 2 and val[0] == 'number':
        out.append(pad + val[1])
    elif isinstance(val, str):
        out.append(pad + encode_string(val))
    elif isinstance(val, list):
        if not val:
            out.append(pad + '[]')
        else:
            out.append(pad + '[')
            for i, item in enumerate(val):
                format_value2(item, indent + 1, out)
                if i < len(val) - 1:
                    out[-1] += ','
            out.append(pad + ']')
    elif isinstance(val, dict):
        if not val:
            out.append(pad + '{}')
        else:
            out.append(pad + '{')
            keys = sorted(val.keys(), key=lambda k: k.encode('utf-16-be'))
            for i, k in enumerate(keys):
                sub = []
                format_value2(val[k], indent + 1, sub)
                key_str = encode_string(k)
                value_line = sub[0][len('  '*(indent+1)):]
                line = pad + '  ' + key_str + ': ' + value_line
                out.append(line)
                if len(sub) > 1:
                    out.extend(sub[1:])
                if i < len(keys) - 1:
                    out[-1] += ','
            out.append(pad + '}')

def main():
    data = sys.stdin.buffer.read()
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        print("ERR")
        return
    try:
        p = Parser(s)
        val = p.parse()
    except Exception:
        print("ERR")
        return
    out = []
    format_value2(val, 0, out)
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
