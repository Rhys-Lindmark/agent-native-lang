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


def decode(s: str) -> str:
    out = []
    i = 0
    n = len(s)
    while i < n:
        # Parse count: one or more digits, first digit must be 1-9
        if not s[i].isdigit() or s[i] == '0':
            return "ERR"
        start = i
        i += 1
        while i < n and s[i].isdigit():
            i += 1
        count = int(s[start:i])
        if i >= n:
            return "ERR"
        ch = s[i]
        if not (('A' <= ch <= 'Z') or ('a' <= ch <= 'z')):
            return "ERR"
        i += 1
        out.append(ch * count)
    return "".join(out)


def main() -> None:
    data = sys.stdin.read()
    lines = data.split("\n")
    results = []
    for line in lines:
        if line == "":
            continue
        if len(line) < 2 or line[1] != " ":
            # Malformed command line; task guarantees well-formed commands,
            # but be safe: skip if not matching format.
            continue
        cmd = line[0]
        rest = line[2:]
        if cmd == "E":
            results.append(encode(rest))
        elif cmd == "D":
            results.append(decode(rest))
        else:
            # Unknown command; task says input is E or D, ignore otherwise.
            continue
    sys.stdout.write("\n".join(results))
    if results:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
