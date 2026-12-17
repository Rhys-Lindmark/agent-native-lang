import sys
import re

def encode(s):
    if not s:
        return ""
    result = []
    count = 1
    for i in range(1, len(s)):
        if s[i] == s[i-1]:
            count += 1
        else:
            result.append(f"{count}{s[i-1]}")
            count = 1
    result.append(f"{count}{s[-1]}")
    return "".join(result)

def decode(s):
    if not s:
        return ""

    pattern = r'^(\d+[A-Za-z])+$'
    if not re.fullmatch(pattern, s):
        return "ERR"

    parts = re.findall(r'(\d+)([A-Za-z])', s)
    result = []
    for num_str, char in parts:
        try:
            num = int(num_str)
        except ValueError:
            return "ERR"
        if num < 1:
            return "ERR"
        result.append(char * num)
    return "".join(result)

def main():
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line:
            continue
        parts = line.split(' ', 1)
        if len(parts) < 2:
            continue
        cmd, s = parts[0], parts[1]
        if cmd == 'E':
            print(encode(s))
        elif cmd == 'D':
            print(decode(s))
        else:
            continue

if __name__ == "__main__":
    main()
