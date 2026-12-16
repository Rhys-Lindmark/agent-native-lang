import sys


def encode(s: str) -> str:
    if not s:
        return ""
    parts = []
    prev = s[0]
    count = 1
    for ch in s[1:]:
        if ch == prev:
            count += 1
        else:
            parts.append(str(count))
            parts.append(prev)
            prev = ch
            count = 1
    parts.append(str(count))
    parts.append(prev)
    return "".join(parts)


def decode(s: str) -> str:
    if s == "":
        return ""
    result = []
    i = 0
    n = len(s)
    while i < n:
        # parse count
        j = i
        while j < n and s[j].isdigit():
            j += 1
        if j == i:
            return "ERR"  # no digits
        count_str = s[i:j]
        # no leading zeros (unless count is single "0", but 0 is invalid anyway)
        if len(count_str) > 1 and count_str[0] == '0':
            return "ERR"
        if count_str == "0":
            return "ERR"
        if j >= n:
            return "ERR"  # no letter after count
        letter = s[j]
        if not (('A' <= letter <= 'Z') or ('a' <= letter <= 'z')):
            return "ERR"
        result.append(letter * int(count_str))
        i = j + 1
    return "".join(result)


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line == "":
            continue
        if len(line) < 2 or line[1] != " ":
            # malformed command line; treat as invalid? Task says format is 'X s'
            # We'll be safe and skip/ERR based on command
            continue
        cmd = line[0]
        s = line[2:]
        if cmd == "E":
            out.append(encode(s))
        elif cmd == "D":
            out.append(decode(s))
        else:
            out.append("ERR")
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
