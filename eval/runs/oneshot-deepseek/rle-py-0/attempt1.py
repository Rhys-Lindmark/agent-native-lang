import sys


def encode(s: str) -> str:
    if not s:
        return ""
    out = []
    count = 1
    prev = s[0]
    for ch in s[1:]:
        if ch == prev:
            count += 1
        else:
            out.append(f"{count}{prev}")
            prev = ch
            count = 1
    out.append(f"{count}{prev}")
    return "".join(out)


def decode(s: str):
    # returns decoded string, or None if invalid
    if s == "":
        return ""
    result = []
    i = 0
    n = len(s)
    while i < n:
        # parse count: one or more digits, no leading zero unless count is single '0'
        start = i
        if not s[i].isdigit():
            return None
        if s[i] == '0':
            # leading zero not allowed, and count must be >= 1
            return None
        while i < n and s[i].isdigit():
            i += 1
        count_str = s[start:i]
        # count_str has no leading zero, and is non-empty
        if i >= n:
            return None  # missing letter
        letter = s[i]
        if not ('A' <= letter <= 'Z' or 'a' <= letter <= 'z'):
            return None
        i += 1
        result.append(letter * int(count_str))
    return "".join(result)


def main():
    out_lines = []
    for line in sys.stdin:
        # strip only trailing newline (and \r), preserve content
        line = line.rstrip('\n')
        if line.endswith('\r'):
            line = line[:-1]
        if line == "":
            continue
        # command is first char, then a space, then rest
        if len(line) < 2 or line[1] != ' ':
            # malformed command line; treat as invalid? Task says each input line is E/D + space + rest.
            # For safety, if starts with 'D', treat rest as invalid -> ERR; if 'E', encode? 
            # But spec guarantees format, so we can handle gracefully.
            cmd = line[0] if line else ''
            rest = line[2:] if len(line) >= 2 else ''
        else:
            cmd = line[0]
            rest = line[2:]
        if cmd == 'E':
            out_lines.append(encode(rest))
        elif cmd == 'D':
            decoded = decode(rest)
            if decoded is None:
                out_lines.append("ERR")
            else:
                out_lines.append(decoded)
        else:
            # Unknown command; spec doesn't define. Could output ERR.
            out_lines.append("ERR")
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
