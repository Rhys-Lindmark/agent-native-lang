import sys


def encode(s: str) -> str:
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


def decode(s: str):
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        if not s[i].isdigit():
            return None
        start = i
        while i < n and s[i].isdigit():
            i += 1
        count_str = s[start:i]
        if count_str[0] == '0':
            return None
        if i >= n:
            return None
        letter = s[i]
        if not (('A' <= letter <= 'Z') or ('a' <= letter <= 'z')):
            return None
        i += 1
        count = int(count_str)
        out.append(letter * count)
    return "".join(out)


def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    results = []
    for line in lines:
        if line == "":
            continue
        if len(line) < 2 or line[1] != " ":
            continue
        cmd = line[0]
        rest = line[2:]
        if cmd == "E":
            results.append(encode(rest))
        elif cmd == "D":
            decoded = decode(rest)
            if decoded is None:
                results.append("ERR")
            else:
                results.append(decoded)
    sys.stdout.write("\n".join(results))
    if results:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
