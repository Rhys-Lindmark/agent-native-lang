import sys


def encode(s: str) -> str:
    if not s:
        return ""
    parts = []
    count = 1
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            parts.append(f"{count}{s[i - 1]}")
            count = 1
    parts.append(f"{count}{s[-1]}")
    return "".join(parts)


def decode(s: str) -> str:
    if s == "":
        return ""
    i = 0
    n = len(s)
    out = []
    while i < n:
        start = i
        # count must be digits
        if not s[i].isdigit():
            return "ERR"
        while i < n and s[i].isdigit():
            i += 1
        count_str = s[start:i]
        if count_str[0] == "0":
            return "ERR"
        if i >= n:
            return "ERR"
        ch = s[i]
        if not ch.isalpha() or not ch.isascii():
            return "ERR"
        i += 1
        out.append(ch * int(count_str))
    return "".join(out)


def process_line(line: str) -> str | None:
    if line == "":
        return None
    if len(line) < 2 or line[1] != " ":
        return None
    cmd = line[0]
    arg = line[2:]
    if cmd == "E":
        return encode(arg)
    if cmd == "D":
        return decode(arg)
    return None


def selftest():
    # Encoding rules
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("") == ""
    assert encode("a") == "1a"
    assert encode("aA") == "1a1A"
    assert encode("aAaA") == "1a1A1a1A"
    assert encode("abc") == "1a1b1c"

    # Decoding valid cases
    assert decode("3a1b") == "aaab"
    assert decode("") == ""
    assert decode("1a") == "a"
    assert decode("12z") == "z" * 12
    assert decode("2a2a") == "aaaa"
    assert decode("10a1b") == "a" * 10 + "b"

    # Decoding invalid cases
    assert decode("0a") == "ERR"
    assert decode("00a") == "ERR"
    assert decode("01a") == "ERR"
    assert decode("a") == "ERR"
    assert decode("3") == "ERR"
    assert decode("3ab") == "ERR"
    assert decode("3a1") == "ERR"
    assert decode("3a0b") == "ERR"
    assert decode("-1a") == "ERR"
    assert decode("3a 1b") == "ERR"
    assert decode("3a1b2") == "ERR"
    assert decode("3!") == "ERR"

    # Round-trip
    for s in ["", "a", "aaab", "abc", "aA", "zzzzzzzzzzzz", "aAaA"]:
        assert decode(encode(s)) == s


def main():
    out = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if line == "":
            continue
        result = process_line(line)
        if result is not None:
            out.append(result)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
