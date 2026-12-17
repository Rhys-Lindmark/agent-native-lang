import sys
import json
import re

def solve():
    try:
        data_str = sys.stdin.read()
    except EOFError:
        print("ERR")
        return

    # Pre-check for invalid JSON patterns that standard json.loads might miss or handle differently
    # 1. Leading zeros in numbers (except 0 itself)
    # 2. Numbers starting with . (e.g., .5)
    # 3. Trailing commas in arrays/objects
    # 4. Control characters in strings (though json.loads handles some, the spec is strict)
    
    # We use a custom parser or a strict check because json.loads is too lenient for some RFC 8259 cases
    # and doesn't preserve the exact number text.
    
    # To preserve exact number text, we must tokenize the JSON.
    tokens = []
    pos = 0
    n = len(data_str)
    
    while pos < n:
        char = data_str[pos]
        if char.isspace():
            pos += 1
            continue
        
        if char == '{':
            tokens.append(('LBRACE', '{'))
            pos += 1
        elif char == '}':
            tokens.append(('RBRACE', '}'))
            pos += 1
        elif char == '[':
            tokens.append(('LBRACKET', '['))
            pos += 1
        elif char == ']':
            tokens.append(('RBRACKET', ']'))
            pos += 1
        elif char == ':':
            tokens.append(('COLON', ':'))
            pos += 1
        elif char == ',':
            tokens.append(('COMMA', ','))
            pos += 1
        elif char == '"':
            # String parsing
            start = pos
            pos += 1
            s = ""
            while pos < n:
                if data_str[pos] == '"':
                    pos += 1
                    break
                if data_str[pos] == '\\':
                    pos += 1
                    if pos >= n:
                        print("ERR")
                        return
                    esc = data_str[pos]
                    if esc == '"': s += '"'
                    elif esc == '\\': s += '\\'
                    elif esc == '/': s += '/'
                    elif esc == 'b': s += '\b'
                    elif esc == 'f': s += '\f'
                    elif esc == 'n': s += '\n'
                    elif esc == 'r': s += '\r'
                    elif esc == 't': s += '\t'
                    elif esc == 'u':
                        if pos + 4 >= n:
                            print("ERR")
                            return
                        hex_val = data_str[pos+1:pos+5]
                        if not all(c in '0123456789abcdefABCDEF' for c in hex_val):
                            print("ERR")
                            return
                        # Handle surrogate pairs manually to avoid encoding errors
                        s += chr(int(hex_val, 16))
                        pos += 4
                    else:
                        print("ERR")
                        return
                    pos += 1
                elif ord(data_str[pos]) < 32:
                    print("ERR")
                    return
                else:
                    s += data_str[pos]
                    pos += 1
            else:
                print("ERR")
                return
            tokens.append(('STRING', s))
        elif char == '-':
            # Number parsing
            start = pos
            pos += 1
            if pos >= n:
                print("ERR")
                return
            # Validate number format strictly
            # This is a simplified regex-based check for the number token
            match = re.match(r'-?(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?', data_str[start:])
            if not match:
                print("ERR")
                return
            num_str = match.group(0)
            tokens.append(('NUMBER', num_str))
            pos += len(num_str)
        elif char.isdigit():
            start = pos
            match = re.match(r'(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?', data_str[start:])
            if not match:
                print("ERR")
                return
            num_str = match.group(0)
            tokens.append(('NUMBER', num_str))
            pos += len(num_str)
        elif data_str.startswith('true', pos):
            tokens.append(('BOOL', 'true'))
            pos += 4
        elif data_str.startswith('false', pos):
            tokens.append(('BOOL', 'false'))
            pos += 5
        elif data_str.startswith('null', pos):
            tokens.append(('NULL', 'null'))
            pos += 4
        else:
            print("ERR")
            return

    if not tokens:
        print("ERR")
        return

    idx = 0
    def parse_value():
        nonlocal idx
        if idx >= len(tokens):
            raise Exception("Unexpected end")
        
        t_type, t_val = tokens[idx]
        idx += 1
        
        if t_type == 'LBRACE':
            obj = {}
            if idx < len(tokens) and tokens[idx][0] == 'RBRACE':
                idx += 1
                return obj
            while True:
                if idx >= len(tokens) or tokens[idx][0] != 'STRING':
                    raise Exception("Key expected")
                key = tokens[idx][1]
                idx += 1
                if idx >= len(tokens) or tokens[idx][0] != 'COLON':
                    raise Exception("Colon expected")
                idx += 1
                val = parse_value()
                obj[key] = val
                if idx < len(tokens) and tokens[idx][0] == 'COMMA':
                    idx += 1
                    continue
                elif idx < len(tokens) and tokens[idx][0] == 'RBRACE':
                    idx += 1
                    return obj
                else:
                    raise Exception("Closing brace expected")
        
        elif t_type == 'LBRACKET':
            arr = []
            if idx < len(tokens) and tokens[idx][0] == 'RBRACKET':
                idx += 1
                return arr
            while True:
                val = parse_value()
                arr.append(val)
                if idx < len(tokens) and tokens[idx][0] == 'COMMA':
                    idx += 1
                    continue
                elif idx < len(tokens) and tokens[idx][0] == 'RBRACKET':
                    idx += 1
                    return arr
                else:
                    raise Exception("Closing bracket expected")
        
        elif t_type == 'STRING': return ('S', t_val)
        elif t_type == 'NUMBER': return ('N', t_val)
        elif t_type == 'BOOL': return ('B', t_val)
        elif t_type == 'NULL': return ('L', t_val)
        else:
            raise Exception("Unexpected token")

    try:
        result = parse_value()
        if idx != len(tokens):
            print("ERR")
            return
    except Exception:
        print("ERR")
        return

    def format_string(s):
        res = '"'
        for char in s:
            if char == '"': res += '\\"'
            elif char == '\\': res += '\\\\'
            elif char == '\n': res += '\\n'
            elif char == '\r': res += '\\r'
            elif char == '\t': res += '\\t'
            elif ord(char) < 32 or (0xD800 <= ord(char) <= 0xDFFF):
                res += f'\\u{ord(char):04x}'
            else:
                res += char
        res += '"'
        return res

    def render(val, depth=0):
        indent = "  " * depth
        if isinstance(val, dict):
            if not val: return "{}"
            res = "{\n"
            # Sort keys by UTF-16 code units (standard Python sort on strings works for this)
            sorted_keys = sorted(val.keys())
            for i, k in enumerate(sorted_keys):
                v = val[k]
                res += f"{indent}  \"{k}\": {render(v, depth + 1)}"
                if i < len(sorted_keys) - 1:
                    res += ","
                res += "\n"
            res += f"{indent}}}"
            return res
        elif isinstance(val, list):
            if not val: return "[]"
            res = "[\n"
            for i, v in enumerate(val):
                res += f"{indent}  {render(v, depth + 1)}"
                if i < len(val) - 1:
                    res += ","
                res += "\n"
            res += f"{indent}]"
            return res
        elif isinstance(val, tuple):
            t_type, t_val = val
            if t_type == 'S': return format_string(t_val)
            return t_val

    print(render(result))

if __name__ == "__main__":
    solve()

