import sys


def encode(s: str) -> str:
    if s == "":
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
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        # parse count
        if not s[i].isdigit():
            return "ERR"
        start = i
        if s[i] == '0':
            # leading zero not allowed; a single '0' is also invalid since count >= 1
            return "ERR"
        while i < n and s[i].isdigit():
            i += 1
        if i == start:
            return "ERR"
        count = int(s[start:i])
        if count < 1:
            return "ERR"
        if i >= n:
            return "ERR"
        c = s[i]
        if not (('A' <= c <= 'Z') or ('a' <= c <= 'z')):
            return "ERR"
        i += 1
        out.append(c * count)
    return "".join(out)


def process_line(line: str) -> str:
    # line has no trailing newline
    if line == "":
        return None  # skip
    if len(line) >= 2 and line[0] in ("E", "D") and line[1] == " ":
        cmd = line[0]
        rest = line[2:]
        if cmd == "E":
            return encode(rest)
        else:
            return decode(rest)
    # Not a valid command form; per spec only E/D lines appear, but handle gracefully
    return "ERR"


def selftest():
    # Encoding rules
    assert encode("") == ""
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("a") == "1a"
    assert encode("ab") == "1a1b"
    assert encode("aabb") == "2a2b"
    assert encode("AaA") == "1A1a1A"
    assert encode("aaaaaa") == "6a"
    assert encode("abbbbbbbbbbb") == "1a11b"

    # Decoding rules
    assert decode("") == ""
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("1a") == "a"
    assert decode("2a2a") == "aaaa"
    assert decode("10a") == "a" * 10
    assert decode("1A1a1A") == "AaA"

    # Decoding invalid cases
    assert decode("0a") == "ERR"
    assert decode("00a") == "ERR"
    assert decode("01a") == "ERR"
    assert decode("a") == "ERR"
    assert decode("1") == "ERR"
    assert decode("1ab") == "ERR"
    assert decode("a1b") == "ERR"
    assert decode("1a2") == "ERR"
    assert decode("1a0b") == "ERR"
    assert decode("1a1") == "ERR"
    assert decode("+1a") == "ERR"
    assert decode("1 a") == "ERR"
    assert decode("1a 1b") == "ERR"
    assert decode("1a1b1") == "ERR"
    assert decode(" 1a") == "ERR"
    assert decode("1a-") == "ERR"
    assert decode("2a3") == "ERR"
    assert decode("1a1b1c1d") == "abcd"
    assert decode("1a1b1c1d1") == "ERR"
    assert decode("2a2a2a") == "aaaaaa"
    assert decode("1a1") == "ERR"
    assert decode("1aa") == "ERR"
    assert decode("0") == "ERR"
    assert decode("000") == "ERR"
    assert decode("01") == "ERR"
    assert decode("1z0a") == "ERR"
    assert decode("1Z") == "Z"
    assert decode("1z") == "z"
    assert decode("9z") == "z" * 9
    assert decode("100a") == "a" * 100

    # Round-trip checks
    for s in ["", "a", "aa", "ab", "aaab", "zzzzzzzzzzzz", "AaA", "aabbcc", "abcabc"]:
        assert decode(encode(s)) == s

    # process_line behavior
    assert process_line("") is None
    assert process_line("E aaab") == "3a1b"
    assert process_line("D 3a1b") == "aaab"
    assert process_line("D 0a") == "ERR"
    assert process_line("E ") == ""
    assert process_line("D ") == ""


def main():
    data = sys.stdin.read().splitlines()
    out_lines = []
    for line in data:
        # Skip completely empty lines
        if line == "":
            continue
        # A line may have trailing \r on some platforms; strip it
        if line.endswith("\r"):
            line = line[:-1]
        res = process_line(line)
        if res is None:
            continue
        out_lines.append(res)
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
