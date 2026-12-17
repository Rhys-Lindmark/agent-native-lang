import sys


def encode(s: str) -> str:
    if not s:
        return ""
    out = []
    prev = s[0]
    count = 1
    for ch in s[1:]:
        if ch == prev:
            count += 1
        else:
            out.append(str(count))
            out.append(prev)
            prev = ch
            count = 1
    out.append(str(count))
    out.append(prev)
    return "".join(out)


def decode(s: str):
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        # parse count
        start = i
        while i < n and s[i].isdigit() and s[i].isascii():
            i += 1
        if i == start:
            return None  # no digits
        count_str = s[start:i]
        if count_str[0] == '0':
            return None  # leading zero or zero
        # parse letter
        if i >= n:
            return None
        ch = s[i]
        if not (('A' <= ch <= 'Z') or ('a' <= ch <= 'z')):
            return None
        i += 1
        out.append(ch * int(count_str))
    return "".join(out)


def main():
    data = sys.stdin.buffer.read().decode('utf-8', errors='replace')
    lines = data.split('\n')
    results = []
    for line in lines:
        if line == "":
            continue
        if len(line) < 2 or line[1] != ' ':
            # Malformed command line; skip or treat? Task says format is "E <s>" or "D <s>".
            # We'll just skip lines that don't match, but to be safe, handle gracefully.
            # Actually the spec says each input line is `E <s>` or `D <s>`. Skip empty lines only.
            # If a line doesn't fit, we can ignore it (no output specified). We'll skip.
            continue
        cmd = line[0]
        rest = line[2:]
        if cmd == 'E':
            results.append(encode(rest))
        elif cmd == 'D':
            decoded = decode(rest)
            if decoded is None:
                results.append("ERR")
            else:
                results.append(decoded)
        else:
            # Unknown command; skip
            continue
    sys.stdout.write("\n".join(results))
    if results:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
    sys.exit(0)
