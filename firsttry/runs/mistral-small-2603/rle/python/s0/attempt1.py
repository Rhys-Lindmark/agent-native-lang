import sys

def encode(s: str) -> str:
    if not s:
        return ""
    result = []
    current_char = s[0]
    count = 1
    for char in s[1:]:
        if char == current_char:
            count += 1
        else:
            result.append(f"{count}{current_char}")
            current_char = char
            count = 1
    result.append(f"{count}{current_char}")
    return "".join(result)

def decode(s: str) -> str:
    if not s:
        return ""
    result = []
    i = 0
    while i < len(s):
        if not s[i].isdigit():
            return "ERR"
        j = i
        while j < len(s) and s[j].isdigit():
            j += 1
        if j == i:
            return "ERR"
        try:
            count = int(s[i:j])
        except ValueError:
            return "ERR"
        if count < 1:
            return "ERR"
        if j >= len(s):
            return "ERR"
        char = s[j]
        result.append(char * count)
        i = j + 1
    return "".join(result)

def main():
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line:
            continue
        parts = line.split(' ', 1)
        if len(parts) != 2:
            continue
        cmd, s = parts
        if cmd == 'E':
            print(encode(s))
        elif cmd == 'D':
            print(decode(s))

if __name__ == "__main__":
    main()
