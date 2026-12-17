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
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        # read count
        j = i
        while j < n and s[j].isdigit():
            j += 1
        if j == i:
            raise ValueError("no count")
        count_str = s[i:j]
        if count_str[0] == '0':
            raise ValueError("leading zero")
        count = int(count_str)
        if count < 1:
            raise ValueError("count < 1")
        if j >= n:
            raise ValueError("no letter")
        ch = s[j]
        if not (('A' <= ch <= 'Z') or ('a' <= ch <= 'z')):
            raise ValueError("not a letter")
        out.append(ch * count)
        i = j + 1
    return "".join(out)


def process_line(line: str) -> str:
    cmd = line[0]
    rest = line[2:] if len(line) > 1 else ""
    if cmd == 'E':
        return encode(rest)
    elif cmd == 'D':
        try:
            return decode(rest)
        except ValueError:
            return "ERR"
    else:
        return "ERR"


def selftest() -> None:
    # Encoding rules
    assert encode("") == ""
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("a") == "1a"
    assert encode("ab") == "1a1b"
    assert encode("aaa") == "3a"
    assert encode("aabbaa") == "2a2b2a"
    assert encode("AaA") == "1A1a1A"

    # Decoding rules
    assert decode("") == ""
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("2a2a") == "aaaa"
    assert decode("1a") == "a"
    assert decode("10a") == "a" * 10
    assert decode("1a1b1c") == "abc"

    # Decoding invalid cases -> ERR via process_line
    assert process_line("D 0a") == "ERR"
    assert process_line("D 01a") == "ERR"
    assert process_line("D a") == "ERR"
    assert process_line("D 1") == "ERR"
    assert process_line("D 1a2") == "ERR"
    assert process_line("D 1a2b3") == "ERR"
    assert process_line("D 1 2") == "ERR"
    assert process_line("D 1!") == "ERR"
    assert process_line("D -1a") == "ERR"
    assert process_line("D 1a ") == "ERR"

    # Command handling
    assert process_line("E aaab") == "3a1b"
    assert process_line("E ") == ""
    assert process_line("D 3a1b") == "aaab"
    assert process_line("D ") == ""

    # Large counts
    assert decode("100a") == "a" * 100


def main() -> None:
    selftest()
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line == "":
            continue
        out_lines.append(process_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
