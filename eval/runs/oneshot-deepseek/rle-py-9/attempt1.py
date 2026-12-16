import sys


def encode(s: str) -> str:
    out = []
    i = 0
    n = len(s)
    while i < n:
        j = i + 1
        while j < n and s[j] == s[i]:
            j += 1
        out.append(str(j - i))
        out.append(s[i])
        i = j
    return "".join(out)


def decode(s: str):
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
        if i >= n:
            return None
        ch = s[i]
        if not ch.isalpha() or not ch.isascii():
            return None
        i += 1
        out.append(ch * count)
    return "".join(out)


def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    results = []
    for line in lines:
        if line == "":
            continue
        if len(line) < 2 or line[1] != " ":
            # Malformed command line; per spec only E/D with space are given,
            # but handle gracefully: if it starts with E or D treat rest.
            # We'll just skip unknown.
            if line[0] == 'E':
                s = line[2:] if len(line) >= 2 and line[1] == ' ' else ""
                results.append(encode(s))
            elif line[0] == 'D':
                s = line[2:] if len(line) >= 2 and line[1] == ' ' else ""
                r = decode(s)
                results.append(r if r is not None else "ERR")
            continue
        cmd = line[0]
        s = line[2:]
        if cmd == 'E':
            results.append(encode(s))
        elif cmd == 'D':
            r = decode(s)
            results.append(r if r is not None else "ERR")
        else:
            # Unknown command: skip
            continue
    sys.stdout.write("\n".join(results))
    if results:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
