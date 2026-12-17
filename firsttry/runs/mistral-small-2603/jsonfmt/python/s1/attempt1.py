import sys
import json
import re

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
        if not data.strip():
            print("ERR", end='')
            sys.exit(0)

        # Strip whitespace from both ends
        stripped = data.strip()
        if not stripped:
            print("ERR", end='')
            sys.exit(0)

        # Try to parse the JSON with strict mode
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError:
            print("ERR", end='')
            sys.exit(0)

        # Check for trailing garbage
        # We need to manually check if there's anything after the JSON
        # Since json.loads doesn't tell us where the JSON ends
        try:
            # Try to parse with more strict checking
            # We'll use a more careful approach
            import io
            j = json.JSONDecoder()
            obj, idx = j.raw_decode(stripped)
            if idx < len(stripped.strip()):
                print("ERR", end='')
                sys.exit(0)
        except:
            print("ERR", end='')
            sys.exit(0)

        # Check for invalid number formats in the original string
        # We need to validate that numbers match the expected format
        # This is tricky because we need to parse the original string
        # Let's try to validate the original string for invalid number formats

        # Check for leading zeros in integers
        if re.search(r'(?<!\d)0\d+', stripped):
            print("ERR", end='')
            sys.exit(0)

        # Check for numbers like 1. or .5
        if re.search(r'\b\d+\.\b|\b\.\d+\b', stripped):
            print("ERR", end='')
            sys.exit(0)

        # Check for trailing commas
        if re.search(r',\s*[}\]"\]]', stripped):
            print("ERR", end='')
            sys.exit(0)

        # If we get here, the JSON is valid
        print(canonicalize(parsed), end='\n')
    except Exception:
        print("ERR", end='')
        sys.exit(0)

if __name__ == "__main__":
    main()
