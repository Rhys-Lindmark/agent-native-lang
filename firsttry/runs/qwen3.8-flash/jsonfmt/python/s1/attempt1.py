import sys
import json


def parse_json(text):
    """Parse JSON with strict validation and preserve number literals."""
    # We need to implement a custom parser to:
    # 1. Validate strictly (no trailing commas, no leading zeros, etc.)
    # 2. Preserve the exact text of numbers
    # 3. Handle duplicate keys (last wins)
    # 4. Decode strings properly including surrogate pairs
    
    pos = [0]  # mutable position tracker
    
    def skip_whitespace():
        while pos[0] < len(text) and text[pos[0]] in ' \t\r\n':
            pos[0] += 1
    
    def peek():
        if pos[0] < len(text):
            return text[pos[0]]
        return None
    
    def consume(char):
        if pos[0] < len(text) and text[pos[0]] == char:
            pos[0] += 1
            return True
        return False
    
    def parse_value():
        skip_whitespace()
        ch = peek()
        if ch is None:
            raise ValueError("Unexpected end of input")
        
        if ch == '{':
            return parse_object()
        elif ch == '[':
            return parse_array()
        elif ch == '"':
            return parse_string()
        elif ch == 't':
            return parse_literal('true', True)
        elif ch == 'f':
            return parse_literal('false', False)
        elif ch == 'n':
            return parse_literal('null', None)
        elif ch == '-' or ch.isdigit():
            return parse_number()
        else:
            raise ValueError(f"Unexpected character: {ch}")
    
    def parse_literal(expected, value):
        for c in expected:
            if pos[0] >= len(text) or text[pos[0]] != c:
                raise ValueError(f"Invalid literal")
            pos[0] += 1
        return value
    
    def parse_number():
        start = pos[0]
        
        # Optional minus sign
        if pos[0] < len(text) and text[pos[0]] == '-':
            pos[0] += 1
        
        # Integer part
        if pos[0] >= len(text):
            raise ValueError("Invalid number")
        
        if text[pos[0]] == '0':
            pos[0] += 1
            # After 0, cannot have another digit immediately (leading zero check)
            if pos[0] < len(text) and text[pos[0]].isdigit():
                raise ValueError("Leading zeros not allowed")
        elif text[pos[0]].isdigit():
            while pos[0] < len(text) and text[pos[0]].isdigit():
                pos[0] += 1
        else:
            raise ValueError("Invalid number format")
        
        # Fractional part
        has_fraction = False
        if pos[0] < len(text) and text[pos[0]] == '.':
            pos[0] += 1
            has_fraction = True
            if pos[0] >= len(text) or not text[pos[0]].isdigit():
                raise ValueError("Invalid fraction")
            while pos[0] < len(text) and text[pos[0]].isdigit():
                pos[0] += 1
        
        # Exponent part
        if pos[0] < len(text) and text[pos[0]] in ('e', 'E'):
            pos[0] += 1
            if pos[0] < len(text) and text[pos[0]] in ('+', '-'):
                pos[0] += 1
            if pos[0] >= len(text) or not text[pos[0]].isdigit():
                raise ValueError("Invalid exponent")
            while pos[0] < len(text) and text[pos[0]].isdigit():
                pos[0] += 1
        
        num_text = text[start:pos[0]]
        
        # Additional validation: ensure it's a valid number by trying to convert
        # But we keep the original text for output
        try:
            float(num_text)
        except ValueError:
            raise ValueError("Invalid number")
        
        return ('number', num_text)
    
    def parse_string():
        if not consume('"'):
            raise ValueError("Expected string")
        
        chars = []
        while pos[0] < len(text):
            ch = text[pos[0]]
            pos[0] += 1
            
            if ch == '"':
                break
            elif ch == '\\':
                if pos[0] >= len(text):
                    raise ValueError("Unexpected end in string escape")
                esc = text[pos[0]]
                pos[0] += 1
                
                if esc == '"':
                    chars.append('"')
                elif esc == '\\':
                    chars.append('\\')
                elif esc == '/':
                    chars.append('/')
                elif esc == 'b':
                    chars.append('\b')
                elif esc == 'f':
                    chars.append('\f')
                elif esc == 'n':
                    chars.append('\n')
                elif esc == 'r':
                    chars.append('\r')
                elif esc == 't':
                    chars.append('\t')
                elif esc == 'u':
                    # Parse 4 hex digits
                    if pos[0] + 4 > len(text):
                        raise ValueError("Incomplete unicode escape")
                    hex_str = text[pos[0]:pos[0]+4]
                    pos[0] += 4
                    
                    try:
                        code_point = int(hex_str, 16)
                    except ValueError:
                        raise ValueError("Invalid unicode escape")
                    
                    # Check if it's a high surrogate
                    if 0xD800 <= code_point <= 0xDBFF:
                        # Look for low surrogate
                        if pos[0] + 6 > len(text):
                            raise ValueError("Unpaired surrogate")
                        if text[pos[0]] == '\\' and text[pos[0]+1] == 'u':
                            hex_str2 = text[pos[0]+2:pos[0]+6]
                            try:
                                code_point2 = int(hex_str2, 16)
                            except ValueError:
                                raise ValueError("Invalid unicode escape in surrogate pair")
                            
                            if 0xDC00 <= code_point2 <= 0xDFFF:
                                pos[0] += 6
                                # Combine surrogates
                                combined = 0x10000 + ((code_point - 0xD800) << 10) + (code_point2 - 0xDC00)
                                chars.append(chr(combined))
                            else:
                                # Not a valid low surrogate, treat as unpaired
                                chars.append(chr(code_point))
                        else:
                            chars.append(chr(code_point))
                    elif 0xDC00 <= code_point <= 0xDFFF:
                        # Low surrogate without preceding high surrogate
                        raise ValueError("Unpaired surrogate")
                    else:
                        chars.append(chr(code_point))
                else:
                    raise ValueError(f"Unknown escape: \\{esc}")
            elif ord(ch) < 0x20:
                # Raw control characters are not allowed
                raise ValueError("Raw control character in string")
            else:
                chars.append(ch)
        else:
            raise ValueError("Unterminated string")
        
        return ''.join(chars)
    
    def parse_object():
        if not consume('{'):
            raise ValueError("Expected object")
        
        result = {}
        skip_whitespace()
        
        if peek() == '}':
            pos[0] += 1
            return ('object', result)
        
        while True:
            skip_whitespace()
            
            # Parse key
            if peek() != '"':
                raise ValueError("Expected string key")
            key = parse_string()
            
            skip_whitespace()
            
            if not consume(':'):
                raise ValueError("Expected ':' after key")
            
            skip_whitespace()
            
            # Parse value
            value = parse_value()
            
            result[key] = value
            
            skip_whitespace()
            
            if consume(','):
                continue
            elif consume('}'):
                break
            else:
                raise ValueError("Expected ',' or '}' in object")
        
        return ('object', result)
    
    def parse_array():
        if not consume('['):
            raise ValueError("Expected array")
        
        result = []
        skip_whitespace()
        
        if peek() == ']':
            pos[0] += 1
            return ('array', result)
        
        while True:
            skip_whitespace()
            
            value = parse_value()
            result.append(value)
            
            skip_whitespace()
            
            if consume(','):
                continue
            elif consume(']'):
                break
            else:
                raise ValueError("Expected ',' or ']' in array")
        
        return ('array', result)
    
    # Start parsing
    skip_whitespace()
    
    if pos[0] >= len(text):
        raise ValueError("Empty input")
    
    result = parse_value()
    
    skip_whitespace()
    
    if pos[0] < len(text):
        raise ValueError("Trailing garbage")
    
    return result


def utf16_sort_key(s):
    """Generate sort key based on UTF-16 code units."""
    # Convert string to UTF-16 code units
    encoded = s.encode('utf-16-le')
    # Each code unit is 2 bytes little-endian
    units = []
    for i in range(0, len(encoded), 2):
        unit = int.from_bytes(encoded[i:i+2], byteorder='little')
        units.append(unit)
    return tuple(units)


def encode_string(s):
    """Encode string according to output rules."""
    result = []
    for ch in s:
        cp = ord(ch)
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
        elif cp < 0x20:
            # Other control characters
            result.append(f'\\u{cp:04x}')
        elif 0xD800 <= cp <= 0xDFFF:
            # Unpaired surrogate
            result.append(f'\\u{cp:04x}')
        else:
            result.append(ch)
    return '"' + ''.join(result) + '"'


def serialize(value, indent_level=0):
    """Serialize parsed JSON value to canonical form."""
    indent = '  ' * indent_level
    
    if isinstance(value, tuple):
        kind, data = value
        
        if kind == 'number':
            return data
        
        elif kind == 'object':
            if not data:
                return '{}'
            
            lines = ['{']
            items = sorted(data.items(), key=lambda x: utf16_sort_key(x[0]))
            
            for i, (key, val) in enumerate(items):
                serialized_val = serialize(val, indent_level + 1)
                line = f'{indent}  "{key}": {serialized_val}'
                if i < len(items) - 1:
                    line += ','
                lines.append(line)
            
            lines.append(f'{indent}}}')
            return '\n'.join(lines)
        
        elif kind == 'array':
            if not data:
                return '[]'
            
            lines = ['[']
            for i, item in enumerate(data):
                serialized_item = serialize(item, indent_level + 1)
                line = f'{indent}  {serialized_item}'
                if i < len(data) - 1:
                    line += ','
                lines.append(line)
            
            lines.append(f'{indent}]')
            return '\n'.join(lines)
    
    elif isinstance(value, str):
        return encode_string(value)
    
    elif value is True:
        return 'true'
    
    elif value is False:
        return 'false'
    
    elif value is None:
        return 'null'
    
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def main():
    try:
        stdin_data = sys.stdin.read()
        parsed = parse_json(stdin_data)
        output = serialize(parsed, 0)
        print(output)
    except Exception as e:
        print("ERR")
    
    sys.exit(0)


if __name__ == '__main__':
    main()
