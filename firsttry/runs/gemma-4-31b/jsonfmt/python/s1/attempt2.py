import sys

def solve():
    # Read all input from stdin
    try:
        data = sys.stdin.read()
    except EOFError:
        print("ERR")
        return

    if not data or data.isspace():
        print("ERR")
        return

    pos = 0
    length = len(data)

    def skip_ws():
        nonlocal pos
        while pos < length and data[pos] in ' \t\n\r':
            pos += 1

    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= length:
            raise ValueError("Unexpected EOF")
        
        char = data[pos]
        if char == '{':
            return parse_object()
        elif char == '[':
            return parse_array()
        elif char == '"':
            return parse_string()
        elif char == '-' or '0' <= char <= '9':
            return parse_number()
        elif data.startswith('true', pos):
            nonlocal pos
            pos += 4
            return True
        elif data.startswith('false', pos):
            nonlocal pos
            pos += 5
            return False
        elif data.startswith('null', pos):
            nonlocal pos
            pos += 4
            return None
        else:
            raise ValueError("Invalid character")

    def parse_string():
        nonlocal pos
        pos += 1 # skip opening quote
        res = []
        while pos < length:
            char = data[pos]
            if char == '"':
                pos += 1
                # Handle surrogate pairs from the raw input string
                s = "".join(res)
                # Python handles \uXXXX and surrogate pairs automatically when joining
                # but we need to ensure we don't mangle the internal representation
                return s
            elif char == '\\':
                pos += 1
                if pos >= length: raise ValueError("EOF in string")
                esc = data[pos]
                if esc == '"': res.append('"')
                elif esc == '\\': res.append('\\')
                elif esc == '/': res.append('/')
                elif esc == 'b': res.append('\b')
                elif esc == 'f': res.append('\f')
                elif esc == 'n': res.append('\n')
                elif esc == 'r': res.append('\r')
                elif esc == 't': res.append('\t')
                elif esc == 'u':
                    pos += 1
                    if pos + 3 >= length: raise ValueError("EOF in unicode")
                    hex_val = data[pos:pos+4]
                    if not all('0' <= c <= '9' or 'a' <= c <= 'f' or 'A' <= c <= 'F' for c in hex_val):
                        raise ValueError("Invalid hex")
                    code = int(hex_val, 16)
                    res.append(chr(code))
                    pos += 4
                else:
                    raise ValueError("Invalid escape")
            elif ord(char) < 0x20:
                raise ValueError("Control character in string")
            else:
                res.append(char)
            pos += 1
        raise ValueError("Unclosed string")

    def parse_number():
        nonlocal pos
        start = pos
        if pos < length and data[pos] == '-':
            pos += 1
        if pos >= length: raise ValueError("Invalid number")
        
        if data[pos] == '0':
            pos += 1
            if pos < length and '0' <= data[pos] <= '9':
                raise ValueError("Leading zero")
        elif '1' <= data[pos] <= '9':
            while pos < length and '0' <= data[pos] <= '9':
                pos += 1
        else:
            raise ValueError("Invalid digit")
        
        if pos < length and data[pos] == '.':
            pos += 1
            if pos >= length or not ('0' <= data[pos] <= '9'):
                raise ValueError("Missing digit after dot")
            while pos < length and '0' <= data[pos] <= '9':
                pos += 1
        
        if pos < length and data[pos] in 'eE':
            pos += 1
            if pos >= length: raise ValueError("Missing exponent")
            if pos < length and data[pos] in '+-':
                pos += 1
            if pos >= length or not ('0' <= data[pos] <= '9'):
                raise ValueError("Invalid exponent")
            while pos < length and '0' <= data[pos] <= '9':
                pos += 1
        
        return ("NUM", data[start:pos])

    def parse_array():
        nonlocal pos
        pos += 1 # skip [
        arr = []
        skip_ws()
        if pos < length and data[pos] == ']':
            pos += 1
            return arr
        while True:
            arr.append(parse_value())
            skip_ws()
            if pos >= length: raise ValueError("EOF in array")
            if data[pos] == ']':
                pos += 1
                return arr
            if data[pos] != ',':
                raise ValueError("Expected comma in array")
            pos += 1
            skip_ws()
            if pos < length and data[pos] == ']':
                raise ValueError("Trailing comma")

    def parse_object():
        nonlocal pos
        pos += 1 # skip {
        obj = {}
        skip_ws()
        if pos < length and data[pos] == '}':
            pos += 1
            return obj
        while True:
            skip_ws()
            if pos >= length or data[pos] != '"':
                raise ValueError("Expected key")
            key = parse_string()
            skip_ws()
            if pos >= length or data[pos] != ':':
                raise ValueError("Expected colon")
            pos += 1
            val = parse_value()
            obj[key] = val
            skip_ws()
            if pos >= length: raise ValueError("EOF in object")
            if data[pos] == '}':
                pos += 1
                return obj
            if data[pos] != ',':
                raise ValueError("Expected comma in object")
            pos += 1
            skip_ws()
            if pos < length and data[pos] == '}':
                raise ValueError("Trailing comma")

    try:
        result = parse_value()
        skip_ws()
        if pos != length:
            raise ValueError("Trailing garbage")
    except ValueError:
        print("ERR")
        return

    def format_string(s):
        out = []
        for char in s:
            if char == '"': out.append('\\"')
            elif char == '\\': out.append('\\\\')
            elif char == '\n': out.append('\\n')
            elif char == '\r': out.append('\\r')
            elif char == '\t': out.append('\\t')
            elif ord(char) < 0x20 or 0xD800 <= ord(char) <= 0xDFFF:
                out.append(f"\\u{ord(char):04x}")
            else:
                out.append(char)
        return '"' + "".join(out) + '"'

    def dump(val, indent=0):
        space = "  " * indent
        if isinstance(val, bool):
            return "true" if val else "false"
        if val is None:
            return "null"
        if isinstance(val, tuple) and val[0] == "NUM":
            return val[1]
        if isinstance(val, str):
            return format_string(val)
        if isinstance(val, list):
            if not val: return "[]"
            res = ["["]
            for i, item in enumerate(val):
                res.append(f"{'  ' * (indent + 1)}{dump(item, indent + 1)}")
                if i < len(val) - 1:
                    res[-1] += ","
            res.append(f"{space}]")
            return "\n".join(res)
        if isinstance(val, dict):
            if not val: return "{}"
            res = ["{"]
            sorted_keys = sorted(val.keys())
            for i, key in enumerate(sorted_keys):
                line = f"{'  ' * (indent + 1)}{format_string(key)}: {dump(val[key], indent + 1)}"
                if i < len(sorted_keys) - 1:
                    line += ","
                res.append(line)
            res.append(f"{space}}}") # Fixed f-string by using double brace or simple concatenation
            # Wait, f"{space}}}" is still wrong. Let's use concatenation.
            res[-1] = space + "}"
            return "\n".join(res)
        return "ERR"

    # Correcting the f-string error in dump() logic
    def dump_fixed(val, indent=0):
        space = "  " * indent
        if isinstance(val, bool): return "true" if val else "false"
        if val is None: return "null"
        if isinstance(val, tuple) and val[0] == "NUM": return val[1]
        if isinstance(val, str): return format_string(val)
        if isinstance(val, list):
            if not val: return "[]"
            res = ["["]
            for i, item in enumerate(val):
                line = f"{'  ' * (indent + 1)}{dump_fixed(item, indent + 1)}"
                if i < len(val) - 1: line += ","
                res.append(line)
            res.append(space + "]")
            return "\n".join(res)
        if isinstance(val, dict):
            if not val: return "{}"
            res = ["{"]
            sorted_keys = sorted(val.keys())
            for i, key in enumerate(sorted_keys):
                line = f"{'  ' * (indent + 1)}{format_string(key)}: {dump_fixed(val[key], indent + 1)}"
                if i < len(sorted_keys) - 1: line += ","
                res.append(line)
            res.append(space + "}")
            return "\n".join(res)
        return "ERR"

    print(dump_fixed(result))

if __name__ == "__main__":
    solve()
