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
    out = []
    i = 0
    n = len(s)
    while i < n:
        # parse count
        start = i
        if not s[i].isdigit():
            return None
        # no leading zeros
        if s[i] == '0':
            return None
        while i < n and s[i].isdigit():
            i += 1
        count = int(s[start:i])
        if count < 1:
            return None
        if i >= n:
            return None
        c = s[i]
        if not (('A' <= c <= 'Z') or ('a' <= c <= 'z')):
            return None
        i += 1
        out.append(c * count)
    return "".join(out)

def main():
    out_lines = []
    for raw in sys.stdin:
        line = raw.rstrip('\n')
        if line == "":
            continue
        if len(line) < 2 or line[1] != ' ':
            # malformed command line; skip? Task says each input line is E or D + space
            # We'll treat as skip to be safe, but spec implies format always correct.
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
        else:
            # Unknown command; not specified, skip
            continue
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
