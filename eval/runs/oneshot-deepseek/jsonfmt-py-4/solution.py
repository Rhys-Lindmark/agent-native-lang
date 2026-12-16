import sys
import json
import re

def parse_json(s):
    # We'll implement a strict parser
    class Parser:
        def __init__(self, text):
            self.text = text
            self.pos = 0
            self.len = len(text)
        
        def peek(self):
            if self.pos < self.len:
                return self.text[self.pos]
            return None
        
        def advance(self):
            c = self.text[self.pos]
            self.pos += 1
            return c
        
        def skip_ws(self):
            while self.pos < self.len and self.text[self.pos] in ' \t\r\n':
                self.pos += 1
        
        def parse_value(self):
            self.skip_ws()
            c = self.peek()
            if c is None:
                raise ValueError("empty")
            if c == '{':
                return self.parse_object()
            elif c == '[':
                return self.parse_array()
            elif c == '"':
                return self.parse_string()
            elif c == 't':
                return self.parse_literal('true', True)
            elif c == 'f':
                return self.parse_literal('false', False)
            elif c == 'n':
                return self.parse_literal('null', None)
            elif c == '-' or c.isdigit():
                return self.parse_number()
            else:
                raise ValueError("unexpected")
        
        def parse_literal(self, lit, val):
            if self.text[self.pos:self.pos+len(lit)] == lit:
                self.pos += len(lit)
                return val
            raise ValueError("bad literal")
        
        def parse_number(self):
            start = self.pos
            if self.peek() == '-':
                self.advance()
            # int part
            if self.peek() is None or not self.peek().isdigit():
                raise ValueError("bad number")
            if self.peek() == '0':
                self.advance()
            else:
                while self.peek() is not None and self.peek().isdigit():
                    self.advance()
            # frac
            if self.peek() == '.':
                self.advance()
                if self.peek() is None or not self.peek().isdigit():
                    raise ValueError("bad number")
                while self.peek() is not None and self.peek().isdigit():
                    self.advance()
            # exp
            if self.peek() in ('e', 'E'):
                self.advance()
                if self.peek() in ('+', '-'):
                    self.advance()
                if self.peek() is None or not self.peek().isdigit():
                    raise ValueError("bad number")
                while self.peek() is not None and self.peek().isdigit():
                    self.advance()
            return ('num', self.text[start:self.pos])
        
        def parse_string(self):
            # returns ('str', decoded_string)
            self.advance()  # opening quote
            result = []
            while True:
                if self.pos >= self.len:
                    raise ValueError("unterminated string")
                c = self.advance()
                if c == '"':
                    break
                elif c == '\\':
                    if self.pos >= self.len:
                        raise ValueError("bad escape")
                    e = self.advance()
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
                        if self.pos + 4 > self.len:
                            raise ValueError("bad unicode")
                        hexs = self.text[self.pos:self.pos+4]
                        if not all(ch in '0123456789abcdefABCDEF' for ch in hexs):
                            raise ValueError("bad unicode")
                        self.pos += 4
                        code = int(hexs, 16)
                        # check for surrogate pair
                        if 0xD800 <= code <= 0xDBFF:
                            # high surrogate, need low
                            if self.pos + 6 <= self.len and self.text[self.pos:self.pos+2] == '\\u':
                                hexs2 = self.text[self.pos+2:self.pos+6]
                                if all(ch in '0123456789abcdefABCDEF' for ch in hexs2):
                                    code2 = int(hexs2, 16)
                                    if 0xDC00 <= code2 <= 0xDFFF:
                                        self.pos += 6
                                        combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                        result.append(chr(combined))
                                        continue
                            # unpaired
                            result.append(('surrogate', code))
                        elif 0xDC00 <= code <= 0xDFFF:
                            # unpaired low surrogate
                            result.append(('surrogate', code))
                        else:
                            result.append(chr(code))
                    else:
                        raise ValueError("bad escape")
                elif ord(c) < 0x20:
                    raise ValueError("control char")
                else:
                    result.append(c)
            # Merge surrogate markers into string? We'll keep as list of chars and markers
            # For output, we need to handle unpaired surrogates
            return ('str', result)
        
        def parse_object(self):
            self.advance()  # {
            self.skip_ws()
            obj = {}
            if self.peek() == '}':
                self.advance()
                return ('obj', obj)
            while True:
                self.skip_ws()
                if self.peek() != '"':
                    raise ValueError("expected key")
                key = self.parse_string()[1]
                # key must be a plain string (no unpaired surrogates? Actually keys can have them)
                # We'll convert key to a string for sorting and storage
                key_str = convert_to_output_string(key)
                self.skip_ws()
                if self.peek() != ':':
                    raise ValueError("expected colon")
                self.advance()
                self.skip_ws()
                val = self.parse_value()
                obj[key_str] = val
                self.skip_ws()
                if self.peek() == ',':
                    self.advance()
                    self.skip_ws()
                    if self.peek() == '}':
                        raise ValueError("trailing comma")
                elif self.peek() == '}':
                    self.advance()
                    break
                else:
                    raise ValueError("expected comma or }")
            return ('obj', obj)
        
        def parse_array(self):
            self.advance()  # [
            self.skip_ws()
            arr = []
            if self.peek() == ']':
                self.advance()
                return ('arr', arr)
            while True:
                self.skip_ws()
                val = self.parse_value()
                arr.append(val)
                self.skip_ws()
                if self.peek() == ',':
                    self.advance()
                    self.skip_ws()
                    if self.peek() == ']':
                        raise ValueError("trailing comma")
                elif self.peek() == ']':
                    self.advance()
                    break
                else:
                    raise ValueError("expected comma or ]")
            return ('arr', arr)
    
    def convert_to_output_string(parts):
        # parts is list of chars and ('surrogate', code) tuples
        # We need to produce a string where unpaired surrogates are kept as markers
        # For key sorting, we need the actual UTF-16 code units
        # We'll produce a string that may contain surrogate characters (unpaired) 
        # Python allows that in strings
        out = []
        for p in parts:
            if isinstance(p, tuple):
                out.append(chr(p[1]))
            else:
                out.append(p)
        return ''.join(out)
    
    def sort_key(s):
        # s may contain unpaired surrogates
        # Convert to list of UTF-16 code units
        res = []
        for ch in s:
            o = ord(ch)
            if o > 0xFFFF:
                o -= 0x10000
                high = 0xD800 + (o >> 10)
                low = 0xDC00 + (o & 0x3FF)
                res.append(high)
                res.append(low)
            else:
                res.append(o)
        return res
    
    def encode_string(parts):
        # parts is list of chars and ('surrogate', code) tuples
        out = ['"']
        for p in parts:
            if isinstance(p, tuple):
                code = p[1]
                out.append('\\u%04x' % code)
            else:
                ch = p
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
                    # should not happen since we marked surrogates
                    out.append('\\u%04x' % o)
                else:
                    out.append(ch)
        out.append('"')
        return ''.join(out)
    
    def format_value(val, indent=0):
        typ = val[0]
        if typ == 'num':
            return val[1]
        elif typ == 'str':
            return encode_string(val[1])
        elif typ == 'obj':
            obj = val[1]
            if not obj:
                return '{}'
            keys = sorted(obj.keys(), key=sort_key)
            lines = []
            for k in keys:
                # k is a string possibly with unpaired surrogates
                # We need to encode it as a string
                # Convert k to parts list for encoding
                parts = []
                for ch in k:
                    o = ord(ch)
                    if 0xD800 <= o <= 0xDFFF:
                        parts.append(('surrogate', o))
                    else:
                        parts.append(ch)
                kstr = encode_string(parts)
                vstr = format_value(obj[k], indent+1)
                lines.append('  '*(indent+1) + kstr + ': ' + vstr)
            return '{\n' + ',\n'.join(lines) + '\n' + '  '*indent + '}'
        elif typ == 'arr':
            arr = val[1]
            if not arr:
                return '[]'
            lines = []
            for v in arr:
                lines.append('  '*(indent+1) + format_value(v, indent+1))
            return '[\n' + ',\n'.join(lines) + '\n' + '  '*indent + ']'
        elif typ == 'lit':
            return val[1]
        else:
            raise ValueError("unknown")
    
    # We need to handle literals as ('lit', 'true') etc
    # Modify parse_literal to return ('lit', ...)
    # Actually let's just patch parse_value
    
    # Rework: parse_value returns tagged tuples
    # But parse_literal returns raw bool/None. Let's fix.
    
    # I'll rewrite the parser slightly here in the function
    
    class Parser2(Parser):
        def parse_value(self):
            self.skip_ws()
            c = self.peek()
            if c is None:
                raise ValueError("empty")
            if c == '{':
                return self.parse_object()
            elif c == '[':
                return self.parse_array()
            elif c == '"':
                return self.parse_string()
            elif c == 't':
                self.parse_literal('true')
                return ('lit', 'true')
            elif c == 'f':
                self.parse_literal('false')
                return ('lit', 'false')
            elif c == 'n':
                self.parse_literal('null')
                return ('lit', 'null')
            elif c == '-' or c.isdigit():
                return self.parse_number()
            else:
                raise ValueError("unexpected")
        
        def parse_literal(self, lit):
            if self.text[self.pos:self.pos+len(lit)] == lit:
                self.pos += len(lit)
                return
            raise ValueError("bad literal")
    
    p = Parser2(s)
    p.skip_ws()
    if p.pos >= p.len:
        raise ValueError("empty")
    val = p.parse_value()
    p.skip_ws()
    if p.pos != p.len:
        raise ValueError("trailing garbage")
    return format_value(val)

def main():
    data = sys.stdin.read()
    try:
        result = parse_json(data)
        sys.stdout.write(result + '\n')
    except Exception:
        sys.stdout.write('ERR\n')

if __name__ == '__main__':
    main()
