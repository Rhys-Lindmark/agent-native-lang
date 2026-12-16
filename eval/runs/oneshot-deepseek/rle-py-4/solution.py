import sys

def encode(s):
    if not s:
        return ""
    parts = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        j = i + 1
        while j < n and s[j] == c:
            j += 1
        parts.append(str(j - i))
        parts.append(c)
        i = j
    return "".join(parts)

def decode(s):
    if s == "":
        return ""
    n = len(s)
    i = 0
    out = []
    while i < n:
        # parse count
        if not s[i].isdigit():
            return None
        start = i
        if s[i] == '0':
            return None  # leading zero
        while i < n and s[i].isdigit():
            i += 1
        count_str = s[start:i]
        if i >= n:
            return None
        c = s[i]
        if not c.isalpha():
            return None
        i += 1
        out.append(c * int(count_str))
    return "".join(out)

def main():
    data = sys.stdin.read().split("\n")
    out_lines = []
    for line in data:
        if line == "":
            continue
        if len(line) < 2 or line[1] != ' ':
            # Not matching format; skip? Task says input lines are E/D format.
            continue
        cmd = line[0]
        s = line[2:]
        if cmd == 'E':
            out_lines.append(encode(s))
        elif cmd == 'D':
            res = decode(s)
            if res is None:
                out_lines.append("ERR")
            else:
                out_lines.append(res)
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
