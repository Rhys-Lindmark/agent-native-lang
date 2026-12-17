import sys
import json

def read_input():
    return sys.stdin.read()

def is_valid_json(text):
    """Check if text is valid JSON according to strict rules."""
    # Empty input
    if not text.strip():
        return False
    
    try:
        # Use a custom parser to validate strictly
        parser = StrictJSONParser(text)
        value = parser.parse()
        # Ensure no trailing garbage
        parser.skip_whitespace()
        if parser.pos != len(parser.text):
            return False
        return True
    except Exception:
        return False

class StrictJSONParser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
    
    def skip_whitespace(self):
        while self.pos < len(self.text) and self.text[self.pos] in ' \t\r\n':
            self.pos += 1
    
    def parse(self):
        self.skip_whitespace()
        if self.pos >= len(self.text):
            raise ValueError("Empty")
        return self.parse_value()
    
    def parse_value(self):
        self.skip_whitespace()
        if self.pos >= len(self.text):
            raise ValueError("Unexpected end of input")
        
        ch = self.text[self.pos]
        
        if ch == '{':
            return self.parse_object()
        elif ch == '[':
            return self.parse_array()
        elif ch == '"':
            return self.parse_string()
        elif ch == 't':
            return self.parse_true()
        elif ch == 'f':
            return self.parse_false()
        elif ch == 'n':
            return self.parse_null()
        elif ch == '-' or ch.isdigit():
            return self.parse_number()
        else:
            raise ValueError(f"Invalid character at position {self.pos}: {ch}")
    
    def parse_true(self):
        if self.text[self.pos:self.pos+4] == 'true':
            self.pos += 4
            return True
        raise ValueError("Invalid true")
    
    def parse_false(self):
        if self.text[self.pos:self.pos+5] == 'false':
            self.pos += 5
            return False
        raise ValueError("Invalid false")
    
    def parse_null(self):
        if self.text[self.pos:self.pos+4] == 'null':
            self.pos += 4
            return None
        raise ValueError("Invalid null")
    
    def parse_number(self):
        start = self.pos
        # Optional minus
        if self.pos < len(self.text) and self.text[self.pos] == '-':
            self.pos += 1
        
        # Integer part
        if self.pos >= len(self.text):
            raise ValueError("Invalid number")
        
        if self.text[self.pos] == '0':
            self.pos += 1
            # After leading zero, must not have another digit
            if self.pos < len(self.text) and self.text[self.pos].isdigit():
                raise ValueError("Leading zeros not allowed")
        elif self.text[self.pos].isdigit():
            while self.pos < len(self.text) and self.text[self.pos].isdigit():
                self.pos += 1
        else:
            raise ValueError("Invalid number")
        
        # Fractional part
        has_frac = False
        if self.pos < len(self.text) and self.text[self.pos] == '.':
            has_frac = True
            self.pos += 1
            if self.pos >= len(self.text) or not self.text[self.pos].isdigit():
                raise ValueError("Invalid fraction")
            while self.pos < len(self.text) and self.text[self.pos].isdigit():
                self.pos += 1
        
        # Exponent part
        if self.pos < len(self.text) and self.text[self.pos] in 'eE':
            self.pos += 1
            if self.pos < len(self.text) and self.text[self.pos] in '+-':
                self.pos += 1
            if self.pos >= len(self.text) or not self.text[self.pos].isdigit():
                raise ValueError("Invalid exponent")
            while self.pos < len(self.text) and self.text[self.pos].isdigit():
                self.pos += 1
        
        num_str = self.text[start:self.pos]
        return NumberToken(num_str)
    
    def parse_string(self):
        if self.pos >= len(self.text) or self.text[self.pos] != '"':
            raise ValueError("Expected string")
        self.pos += 1  # skip opening quote
        
        result = []
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            
            if ch == '"':
                self.pos += 1
                return ''.join(result)
            elif ch == '\\':
                self.pos += 1
                if self.pos >= len(self.text):
                    raise ValueError("Unexpected end after escape")
                esc = self.text[self.pos]
                if esc == '"':
                    result.append('"')
                    self.pos += 1
                elif esc == '\\':
                    result.append('\\')
                    self.pos += 1
                elif esc == '/':
                    result.append('/')
                    self.pos += 1
                elif esc == 'b':
                    result.append('\b')
                    self.pos += 1
                elif esc == 'f':
                    result.append('\f')
                    self.pos += 1
                elif esc == 'n':
                    result.append('\n')
                    self.pos += 1
                elif esc == 'r':
                    result.append('\r')
                    self.pos += 1
                elif esc == 't':
                    result.append('\t')
                    self.pos += 1
                elif esc == 'u':
                    # Parse 4 hex digits
                    if self.pos + 4 >= len(self.text):
                        raise ValueError("Incomplete unicode escape")
                    hex_str = self.text[self.pos+1:self.pos+5]
                    if len(hex_str) != 4:
                        raise ValueError("Incomplete unicode escape")
                    for c in hex_str:
                        if c not in '0123456789abcdefABCDEF':
                            raise ValueError("Invalid hex digit in unicode escape")
                    code_point = int(hex_str, 16)
                    self.pos += 5
                    
                    # Check for surrogate pairs
                    if 0xD800 <= code_point <= 0xDBFF:
                        # High surrogate, expect low surrogate
                        if self.pos + 5 < len(self.text) and self.text[self.pos] == '\\' and self.text[self.pos+1] == 'u':
                            hex_str2 = self.text[self.pos+2:self.pos+6]
                            if len(hex_str2) == 4:
                                all_hex = True
                                for c in hex_str2:
                                    if c not in '0123456789abcdefABCDEF':
                                        all_hex = False
                                        break
                                if all_hex:
                                    code_point2 = int(hex_str2, 16)
                                    if 0xDC00 <= code_point2 <= 0xDFFF:
                                        # Valid surrogate pair
                                        combined = 0x10000 + ((code_point - 0xD800) << 10) + (code_point2 - 0xDC00)
                                        result.append(chr(combined))
                                        self.pos += 6
                                        continue
                        # If we get here, it's an unpaired high surrogate
                        # We'll handle this during encoding, but store the raw surrogate
                        result.append(chr(code_point))
                    elif 0xDC00 <= code_point <= 0xDFFF:
                        # Unpaired low surrogate
                        result.append(chr(code_point))
                    else:
                        result.append(chr(code_point))
                else:
                    raise ValueError(f"Unknown escape sequence: \\{esc}")
            elif ord(ch) < 0x20:
                # Raw control characters are not allowed
                raise ValueError("Raw control character in string")
            else:
                result.append(ch)
                self.pos += 1
        
        raise ValueError("Unterminated string")
    
    def parse_object(self):
        self.pos += 1  # skip {
        obj = {}
        
        self.skip_whitespace()
        if self.pos < len(self.text) and self.text[self.pos] == '}':
            self.pos += 1
            return obj
        
        while True:
            self.skip_whitespace()
            if self.pos >= len(self.text):
                raise ValueError("Unexpected end in object")
            
            if self.text[self.pos] != '"':
                raise ValueError("Expected key string")
            
            key = self.parse_string()
            
            self.skip_whitespace()
            if self.pos >= len(self.text) or self.text[self.pos] != ':':
                raise ValueError("Expected colon")
            self.pos += 1
            
            value = self.parse_value()
            obj[key] = value
            
            self.skip_whitespace()
            if self.pos >= len(self.text):
                raise ValueError("Unexpected end in object")
            
            if self.text[self.pos] == '}':
                self.pos += 1
                return obj
            elif self.text[self.pos] == ',':
                self.pos += 1
            else:
                raise ValueError("Expected comma or closing brace")
    
    def parse_array(self):
        self.pos += 1  # skip [
        arr = []
        
        self.skip_whitespace()
        if self.pos < len(self.text) and self.text[self.pos] == ']':
            self.pos += 1
            return arr
        
        while True:
            value = self.parse_value()
            arr.append(value)
            
            self.skip_whitespace()
            if self.pos >= len(self.text):
                raise ValueError("Unexpected end in array")
            
            if self.text[self.pos] == ']':
                self.pos += 1
                return arr
            elif self.text[self.pos] == ',':
                self.pos += 1
                self.skip_whitespace()
                # Check for trailing comma
                if self.pos < len(self.text) and self.text[self.pos] == ']':
                    raise ValueError("Trailing comma in array")
            else:
                raise ValueError("Expected comma or closing bracket")


class NumberToken:
    def __init__(self, text):
        self.text = text
    
    def __repr__(self):
        return f"NumberToken({self.text!r})"


def encode_string(s):
    """Encode a Python string as a JSON string with proper escaping."""
    result = ['"']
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
            result.append(f'\\u{cp:04x}')
        elif 0xD800 <= cp <= 0xDFFF:
            # Surrogate - output as \uXXXX
            result.append(f'\\u{cp:04x}')
        else:
            result.append(ch)
    result.append('"')
    return ''.join(result)


def format_value(value, indent_level):
    """Format a parsed JSON value into canonical form."""
    indent = '  ' * indent_level
    next_indent = '  ' * (indent_level + 1)
    
    if isinstance(value, dict):
        if not value:
            return '{}'
        
        lines = ['{']
        keys = sorted(value.keys(), key=lambda k: utf16_sort_key(k))
        for i, key in enumerate(keys):
            val_str = format_value(value[key], indent_level + 1)
            encoded_key = encode_string(key)
            comma = ',' if i < len(keys) - 1 else ''
            lines.append(f'{next_indent}{encoded_key}: {val_str}{comma}')
        lines.append(f'{indent}}}')
        return '\n'.join(lines)
    
    elif isinstance(value, list):
        if not value:
            return '[]'
        
        lines = ['[']
        for i, item in enumerate(value):
            val_str = format_value(item, indent_level + 1)
            comma = ',' if i < len(value) - 1 else ''
            lines.append(f'{next_indent}{val_str}{comma}')
        lines.append(f'{indent}]')
        return '\n'.join(lines)
    
    elif isinstance(value, NumberToken):
        return value.text
    
    elif value is True:
        return 'true'
    
    elif value is False:
        return 'false'
    
    elif value is None:
        return 'null'
    
    elif isinstance(value, str):
        return encode_string(value)
    
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def utf16_sort_key(s):
    """Convert string to a tuple of UTF-16 code units for sorting comparison."""
    # In Python, strings are already Unicode. To compare by UTF-16 code units,
    # we need to encode to UTF-16 and extract the code units.
    # For BMP characters (< U+10000), the code unit equals the code point.
    # For supplementary characters (>= U+10000), they are represented as surrogate pairs.
    # JavaScript's default sort compares UTF-16 code units sequentially.
    
    units = []
    for ch in s:
        cp = ord(ch)
        if cp < 0x10000:
            units.append(cp)
        else:
            # Convert to surrogate pair
            cp -= 0x10000
            high = 0xD800 + (cp >> 10)
            low = 0xDC00 + (cp & 0x3FF)
            units.append(high)
            units.append(low)
    return tuple(units)


def main():
    text = read_input()
    
    if not is_valid_json(text):
        print("ERR")
        return
    
    try:
        parser = StrictJSONParser(text)
        value = parser.parse()
        parser.skip_whitespace()
        if parser.pos != len(parser.text):
            print("ERR")
            return
        
        output = format_value(value, 0)
        print(output)
    except Exception:
        print("ERR")


if __name__ == '__main__':
    main()
