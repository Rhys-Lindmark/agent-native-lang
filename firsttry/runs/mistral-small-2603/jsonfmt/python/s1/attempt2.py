import sys
import json

def escape_string(s):
    result = []
    for c in s:
        if c == '"':
            result.append('\\"')
        elif c == '\\':
            result.append('\\\\')
        elif c == '\n':
            result.append('\\n')
        elif c == '\t':
            result.append('\\t')
        elif c == '\r':
            result.append('\\r')
        elif ord(c) < 0x20 or (0xD800 <= ord(c) <= 0xDFFF):
            result.append(f'\\u{ord(c):04x}')
        else:
            result.append(c)
    return '"' + ''.join(result) + '"'

def canonicalize(obj, indent=0):
    indent_str = '  ' * indent
    next_indent_str = '  ' * (indent + 1)

    if isinstance(obj, dict):
        if not obj:
            return '{}'
        lines = []
        for key in sorted(obj.keys()):
            value = obj[key]
            lines.append(f'{next_indent_str}{escape_string(key)}: {canonicalize(value, indent + 1)}')
        return '{\n' + ',\n'.join(lines) + '\n' + indent_str + '}'
    elif isinstance(obj, list):
        if not obj:
            return '[]'
        lines = [next_indent_str + canonicalize(item, indent + 1) for item in obj]
        return '[\n' + ',\n'.join(lines) + '\n' + indent_str + ']'
    elif isinstance(obj, bool) or obj is None:
        return str(obj)
    elif isinstance(obj, (int, float)):
        return str(obj)
    elif isinstance(obj, str):
        return escape_string(obj)
    else:
        raise ValueError(f"Unsupported type: {type(obj)}")

def main():
    try:
        data = sys.stdin.read()
        stripped = data.strip()
        if not stripped:
            print("ERR")
            sys.exit(0)

        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError:
            print("ERR")
            sys.exit(0)

        try:
            obj, idx = json.JSONDecoder().raw_decode(stripped)
            if idx < len(stripped):
                print("ERR")
                sys.exit(0)
        except:
            print("ERR")
            sys.exit(0)

        print(canonicalize(parsed))
    except:
        print("ERR")
        sys.exit(0)

if __name__ == "__main__":
    main()
