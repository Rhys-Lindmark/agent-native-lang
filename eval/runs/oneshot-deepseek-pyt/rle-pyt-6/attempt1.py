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
            out.append(f"{count}{prev}")
            prev = ch
            count = 1
    out.append(f"{count}{prev}")
    return "".join(out)


def decode(s: str) -> str:
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        if not s[i].isdigit():
            return "ERR"
        j = i
        while j < n and s[j].isdigit():
            j += 1
        count_str = s[i:j]
        if count_str[0] == "0":
            return "ERR"
        if j >= n:
            return "ERR"
        ch = s[j]
        if not ch.isalpha():
            return "ERR"
        count = int(count_str)
        out.append(ch * count)
        i = j + 1
    return "".join(out)


def process_line(line: str) -> str | None:
    if line == "":
        return None
    cmd = line[0]
    if cmd == "E":
        rest = line[2:] if len(line) > 2 else ""
        return encode(rest)
    elif cmd == "D":
        rest = line[2:] if len(line) > 2 else ""
        return decode(rest)
    else:
        return "ERR"


def selftest():
    # Encoding rules
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("") == ""
    assert encode("a") == "1a"
    assert encode("aA") == "1a1A"
    assert encode("aabbcc") == "2a2b2c"
    assert encode("ab") == "1a1b"

    # Decoding rules
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("") == ""
    assert decode("1a") == "a"
    assert decode("2a2a") == "aaaa"
    assert decode("1a1A") == "aA"

    # Invalid encodings
    assert decode("0a") == "ERR"
    assert decode("00a") == "ERR"
    assert decode("01a") == "ERR"
    assert decode("a") == "ERR"
    assert decode("3") == "ERR"
    assert decode("3a1") == "ERR"
    assert decode("3a1b2") == "ERR"
    assert decode("3a b") == "ERR"
    assert decode("3a1b ") == "ERR"
    assert decode(" 3a") == "ERR"
    assert decode("3a1b2c3") == "ERR"
    assert decode("1a0b") == "ERR"
    assert decode("123") == "ERR"
    assert decode("2") == "ERR"

    # Round-trip
    for s in ["", "a", "aaab", "aA", "aabbcc", "zzzzzzzzzzzz", "ab"]:
        assert decode(encode(s)) == s

    # process_line
    assert process_line("") is None
    assert process_line("E aaab") == "3a1b"
    assert process_line("D 3a1b") == "aaab"
    assert process_line("D 0a") == "ERR"
    assert process_line("E ") == ""
    assert process_line("D ") == ""


def main():
    selftest()
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line == "":
            continue
        result = process_line(line)
        if result is not None:
            print(result)


if __name__ == "__main__":
    main()
