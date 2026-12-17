import sys

def int_to_roman(num):
    val = [
        1000, 900, 500, 400,
        100, 90, 50, 40,
        10, 9, 5, 4,
        1
    ]
    syb = [
        "M", "CM", "D", "CD",
        "C", "XC", "L", "XL",
        "X", "IX", "V", "IV",
        "I"
    ]
    roman_num = ''
    i = 0
    while num > 0:
        for _ in range(num // val[i]):
            roman_num += syb[i]
            num -= val[i]
        i += 1
    return roman_num

def roman_to_int(s):
    roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    prev_value = 0
    for char in reversed(s):
        value = roman_map.get(char, 0)
        if value == 0:
            return None
        if value < prev_value:
            total -= value
        else:
            total += value
        prev_value = value
    return total

def validate_roman(s):
    try:
        num = roman_to_int(s)
        if num is None:
            return False
        return int_to_roman(num) == s
    except:
        return False

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        if not parts:
            print("ERR")
            continue

        command = parts[0]

        if command == "toroman":
            if len(parts) != 2:
                print("ERR")
                continue
            try:
                num = int(parts[1])
                if num < 1 or num > 3999:
                    print("ERR")
                    continue
                print(int_to_roman(num))
            except ValueError:
                print("ERR")

        elif command == "fromroman":
            if len(parts) != 2:
                print("ERR")
                continue
            s = parts[1]
            if not s.isupper():
                print("ERR")
                continue
            num = roman_to_int(s)
            if num is None or not validate_roman(s):
                print("ERR")
                continue
            if num < 1 or num > 3999:
                print("ERR")
                continue
            print(num)

        elif command == "add":
            if len(parts) != 3:
                print("ERR")
                continue
            s1, s2 = parts[1], parts[2]
            if not (s1.isupper() and s2.isupper()):
                print("ERR")
                continue
            num1 = roman_to_int(s1)
            num2 = roman_to_int(s2)
            if num1 is None or num2 is None or not validate_roman(s1) or not validate_roman(s2):
                print("ERR")
                continue
            if num1 < 1 or num1 > 3999 or num2 < 1 or num2 > 3999:
                print("ERR")
                continue
            total = num1 + num2
            if total < 1 or total > 3999:
                print("ERR")
                continue
            print(int_to_roman(total))

        else:
            print("ERR")

if __name__ == "__main__":
    main()
