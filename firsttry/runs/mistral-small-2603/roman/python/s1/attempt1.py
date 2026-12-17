import sys

class RomanNumerals:
    # Mapping of decimal values to Roman numerals, including subtractive forms
    DECIMAL_TO_ROMAN = [
        (1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
        (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
        (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')
    ]

    ROMAN_TO_DECIMAL = {
        'M': 1000, 'CM': 900, 'D': 500, 'CD': 400,
        'C': 100, 'XC': 90, 'L': 50, 'XL': 40,
        'X': 10, 'IX': 9, 'V': 5, 'IV': 4, 'I': 1
    }

    @classmethod
    def to_roman(cls, num):
        if not (1 <= num <= 3999):
            return None

        result = []
        for value, numeral in cls.DECIMAL_TO_ROMAN:
            while num >= value:
                result.append(numeral)
                num -= value
        return ''.join(result)

    @classmethod
    def from_roman(cls, s):
        if not s:
            return None

        num = 0
        i = 0
        n = len(s)

        while i < n:
            # Check for two-character numerals first (like 'CM', 'IV', etc.)
            if i + 1 < n and s[i:i+2] in cls.ROMAN_TO_DECIMAL:
                num += cls.ROMAN_TO_DECIMAL[s[i:i+2]]
                i += 2
            elif s[i] in cls.ROMAN_TO_DECIMAL:
                num += cls.ROMAN_TO_DECIMAL[s[i]]
                i += 1
            else:
                # Invalid character or malformed numeral
                return None

        # Validate that the numeral is canonical by converting back
        canonical = cls.to_roman(num)
        if canonical != s:
            return None

        return num if 1 <= num <= 3999 else None

def process_line(line):
    line = line.strip()
    if not line:
        return None

    parts = line.split()
    if not parts:
        return None

    command = parts[0]

    if command == 'toroman':
        if len(parts) != 2:
            return 'ERR'
        try:
            num = int(parts[1])
            if num <= 0 or parts[1][0] == '0':  # No sign, no leading zero
                return 'ERR'
            result = RomanNumerals.to_roman(num)
            return result if result is not None else 'ERR'
        except ValueError:
            return 'ERR'

    elif command == 'fromroman':
        if len(parts) != 2:
            return 'ERR'
        result = RomanNumerals.from_roman(parts[1])
        return str(result) if result is not None else 'ERR'

    elif command == 'add':
        if len(parts) != 3:
            return 'ERR'
        s1 = RomanNumerals.from_roman(parts[1])
        s2 = RomanNumerals.from_roman(parts[2])
        if s1 is None or s2 is None:
            return 'ERR'
        total = s1 + s2
        result = RomanNumerals.to_roman(total)
        return result if result is not None else 'ERR'

    else:
        return 'ERR'

def main():
    for line in sys.stdin:
        result = process_line(line)
        if result is not None:
            print(result)

if __name__ == '__main__':
    main()
