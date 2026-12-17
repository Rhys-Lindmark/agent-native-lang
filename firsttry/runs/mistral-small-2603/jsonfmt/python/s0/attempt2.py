import sys
import json
from json.encoder import INFINITY

def canonicalize(value, indent=0):
    if isinstance(value, dict):
        items = []
        for k, v in value.items():
            items.append((k, canonicalize(v, indent + 1)))
        items.sort(key=lambda x: x[0])
        if not items:
            return "{\n}"
        result = "{\n"
        for k, v in items:
            result += "  " * (indent + 1) + f'"{escape_string(k)}": {v},\n'
        result = result.rstrip(",\n") + "\n" + "  " * indent + "}"
        return result
    elif isinstance(value, list):
        elems = [canonicalize(v, indent + 1) for v in value]
        if not elems:
            return "[\n]"
        result = "[\n"
        for elem in elems:
            result += "  " * (indent + 1) + f"{elem},\n"
        result = result.rstrip(",\n") + "\n" + "  " * indent + "]"
        return result
    elif isinstance(value, bool) or value is None:
        return str(value)
    elif isinstance(value, (int, float)):
        if value == INFINITY:
            return "Infinity"
        elif value == -INFINITY:
            return "-Infinity"
        elif value != value:
            return "NaN"
        else:
            return str(value)
    elif isinstance(value, str):
        return f'"{escape_string(value)}"'
    else:
        raise ValueError("Unsupported type")

def escape_string(s):
    def replace_char(c):
        o = ord(c)
        if o == 0x22:
            return '\\"'
        elif o == 0x5C:
            return '\\\\'
        elif o == 0x0A:
            return '\\n'
        elif o == 0x09:
            return '\\t'
        elif o == 0x0D:
            return '\\r'
        elif o < 0x20:
            return f'\\u{o:04x}'
        elif 0xD800 <= o <= 0xDFFF:
            return f'\\u{o:04x}'
        else:
            return c
    return ''.join(replace_char(c) for c in s)

def parse_json(s):
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return None

def main():
    data = sys.stdin.read()
    if not data.strip():
        print("ERR")
        return
    try:
        parsed = json.loads(data)
    except json.JSONDecodeError:
        print("ERR")
        return

    canonical = canonicalize(parsed)
    print(canonical)

if __name__ == "__main__":
    main()
