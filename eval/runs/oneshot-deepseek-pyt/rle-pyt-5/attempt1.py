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
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        if not s[i].isdigit():
            raise ValueError("invalid")
        j = i
        while j < n and s[j].isdigit():
            j += 1
        if j == i:
            raise ValueError("invalid")
        if s[i] == '0':
            raise ValueError("invalid")
        if j >= n:
            raise ValueError("invalid")
        c = s[j]
        if not c.isalpha() or not ('A' <= c <= 'Z' or 'a' <= c <= 'z'):
            raise ValueError("invalid")
        count = int(s[i:j])
        out.append(c * count)
        i = j + 1
    return "".join(out)


def process(line: str) -> str:
    if len(line) < 1:
        return ""
    cmd = line[0]
    if cmd not in ('E', 'D'):
        return "ERR"
    if len(line) < 2 or line[1] != ' ':
        return "ERR"
    arg = line[2:]
    if cmd == 'E':
        for ch in arg:
            if not ('A' <= ch <= 'Z' or 'a' <= ch <= 'z'):
                return "ERR"
        return encode(arg)
    else:
        try:
            return decode(arg)
        except ValueError:
            return "ERR"


def selftest() -> None:
    # Encode rules
    assert encode("") == ""
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("a") == "1a"
    assert encode("aAbB") == "1a1A1b1B"
    assert encode("aaaaabbbbbcccccdddddeeeee") == "5a5b5c5d5e"
    assert encode("ab") == "1a1b"

    # Decode rules
    assert decode("") == ""
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("2a2a") == "aaaa"
    assert decode("1a") == "a"
    assert decode("10a") == "a" * 10
    assert decode("1A1a") == "Aa"

    # Decode invalid cases
    for bad in ["0a", "a", "1", "01a", "1aa", "1a2", "-1a", "1 a", "1a0b", "3", "00a", "1a01b"]:
        try:
            decode(bad)
            raise AssertionError("expected ValueError for " + repr(bad))
        except ValueError:
            pass

    # Round trip
    for s in ["", "a", "aaab", "zzzzzzzzzzzz", "aAbB", "abcabc"]:
        assert decode(encode(s)) == s

    # process
    assert process("E aaab") == "3a1b"
    assert process("D 3a1b") == "aaab"
    assert process("D 0a") == "ERR"
    assert process("E ") == ""
    assert process("D ") == ""
    assert process("E") == "ERR"
    assert process("X foo") == "ERR"


def main() -> None:
    data = sys.stdin.read().splitlines()
    out = []
    for line in data:
        if line == "":
            continue
        out.append(process(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
