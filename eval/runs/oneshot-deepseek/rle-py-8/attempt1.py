import sys

def encode(s: str) -> str:
    if not s:
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        j = i + 1
        while j < n and s[j] == c:
            j += 1
        out.append(str(j - i))
        out.append(c)
        i = j
    return "".join(out)

def decode(s: str) -> str:
    i = 0
    n = len(s)
    out = []
    while i < n:
        if not s[i].isdigit():
            return "ERR"
        start = i
        # first digit
        if s[i] == '0':
            return "ERR"
        while i < n and s[i].isdigit():
            i += 1
        count = int(s[start:i])
        if i >= n:
            return "ERR"
        c = s[i]
        if not (('A' <= c <= 'Z') or ('a' <= c <= 'z')):
            return "ERR"
        i += 1
        out.append(c * count)
    return "".join(out)

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    results = []
    for line in lines:
        if line == "":
            continue
        # command letter + space + rest
        if len(line) < 1:
            continue
        cmd = line[0]
        if cmd in ("E", "D"):
            if len(line) >= 2 and line[1] == ' ':
                rest = line[2:]
            elif len(line) == 1:
                # no space and no rest — invalid format, but per spec input is well-formed
                rest = ""
            else:
                # not matching format; skip or treat as invalid
                continue
            if cmd == "E":
                results.append(encode(rest))
            else:
                results.append(decode(rest))
    sys.stdout.write("\n".join(results))
    if results:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
