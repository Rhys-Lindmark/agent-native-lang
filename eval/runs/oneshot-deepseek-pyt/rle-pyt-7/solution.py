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
        if not s[i].isdigit():
            return "ERR"
        j = i
        while j < n and s[j].isdigit():
            j += 1
        if j == i:
            return "ERR"
        count_str = s[i:j]
        if len(count_str) > 1 and count_str[0] == "0":
            return "ERR"
        if count_str[0] == "0":
            return "ERR"
        if j >= n:
            return "ERR"
        ch = s[j]
        if not (("A" <= ch <= "Z") or ("a" <= ch <= "z")):
            return "ERR"
        count = int(count_str)
        if count < 1:
            return "ERR"
        out.append(ch * count)
        i = j + 1
    return "".join(out)


def process_line(line: str) -> str | None:
    if line == "":
        return None
    if len(line) >= 2 and line[0] in ("E", "D") and line[1] == " ":
        cmd = line[0]
        rest = line[2:]
        if cmd == "E":
            return encode(rest)
        else:
            return decode(rest)
    return None


def selftest() -> None:
    # encode basic
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("") == ""
    assert encode("a") == "1a"
    assert encode("aabbbcc") == "2a3b2c"
    assert encode("AaA") == "1A1a1A"
    assert encode("abc") == "1a1b1c"
    assert encode("aaaaaaaaaa") == "10a"

    # decode basic
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("") == ""
    assert decode("1a") == "a"
    assert decode("2a2a") == "aaaa"
    assert decode("10a") == "a" * 10
    assert decode("1A1a1A") == "AaA"

    # decode invalid cases
    assert decode("0a") == "ERR"
    assert decode("01a") == "ERR"
    assert decode("a") == "ERR"
    assert decode("1") == "ERR"
    assert decode("1a2") == "ERR"
    assert decode("1a1") == "ERR"
    assert decode("1a2b3") == "ERR"
    assert decode(" 1a") == "ERR"
    assert decode("1a ") == "ERR"
    assert decode("1a1b2") == "ERR"
    assert decode("-1a") == "ERR"
    assert decode("1 2") == "ERR"
    assert decode("00a") == "ERR"
    assert decode("1a0b") == "ERR"
    assert decode("1a01b") == "ERR"
    assert decode("1a1b1") == "ERR"
    assert decode("1a2b3c4") == "ERR"
    assert decode("1a1b1c1") == "ERR"
    assert decode("123") == "ERR"
    assert decode("1a1b!") == "ERR"
    assert decode("1a1b1c1d1") == "ERR"

    # process_line
    assert process_line("") is None
    assert process_line("E aaab") == "3a1b"
    assert process_line("D 3a1b") == "aaab"
    assert process_line("D 0a") == "ERR"
    assert process_line("E ") == ""
    assert process_line("D ") == ""
    assert process_line("X abc") is None
    assert process_line("E") is None
    assert process_line("Eabc") is None


def main() -> None:
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line == "":
            continue
        result = process_line(line)
        if result is None:
            continue
        sys.stdout.write(result + "\n")


if __name__ == "__main__":
    selftest()
    main()
