import sys


def encode(s):
    if not s:
        return ""
    result = []
    count = 1
    prev = s[0]
    for ch in s[1:]:
        if ch == prev:
            count += 1
        else:
            result.append(str(count) + prev)
            prev = ch
            count = 1
    result.append(str(count) + prev)
    return "".join(result)


def is_valid_encoding(s):
    i = 0
    n = len(s)
    while i < n:
        # count: decimal integer >= 1, no leading zeros
        start = i
        if not s[i].isdigit():
            return False
        if s[i] == '0':
            return False
        while i < n and s[i].isdigit():
            i += 1
        if i == start:
            return False
        # letter
        if i >= n:
            return False
        if not (('A' <= s[i] <= 'Z') or ('a' <= s[i] <= 'z')):
            return False
        i += 1
    return True


def decode(s):
    if not is_valid_encoding(s):
        return None
    result = []
    i = 0
    n = len(s)
    while i < n:
        start = i
        while i < n and s[i].isdigit():
            i += 1
        count = int(s[start:i])
        ch = s[i]
        i += 1
        result.append(ch * count)
    return "".join(result)


def process_line(line):
    # line is a non-empty line (already stripped of trailing newline)
    if len(line) < 2:
        return None
    cmd = line[0]
    if line[1] != ' ':
        return None
    s = line[2:]
    if cmd == 'E':
        return encode(s)
    elif cmd == 'D':
        decoded = decode(s)
        if decoded is None:
            return "ERR"
        return decoded
    return None


def selftest():
    # Rule: encode basic examples
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("") == ""
    assert encode("a") == "1a"
    assert encode("abc") == "1a1b1c"
    assert encode("aabbcc") == "2a2b2c"
    assert encode("AaA") == "1A1a1A"

    # Rule: decode basic examples
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "zzzzzzzzzzzz"
    assert decode("") == ""
    assert decode("1a") == "a"
    assert decode("2a2a") == "aaaa"
    assert decode("1a1b1c") == "abc"

    # Rule: invalid encodings produce ERR
    assert decode("0a") is None
    assert decode("01a") is None
    assert decode("a") is None
    assert decode("1") is None
    assert decode("1A1") is None
    assert decode("1a1") is None
    assert decode("1a0b") is None
    assert decode("1a 1b") is None
    assert decode("1a1b1") is None
    assert decode("-1a") is None
    assert decode("1a1b1c1d1e1f1g") == "abcdefg"
    assert decode("10a") == "a" * 10
    assert decode("100a") == "a" * 100

    # Rule: valid encoding checks
    assert is_valid_encoding("") is True
    assert is_valid_encoding("3a1b") is True
    assert is_valid_encoding("2a2a") is True
    assert is_valid_encoding("0a") is False
    assert is_valid_encoding("01a") is False
    assert is_valid_encoding("1") is False
    assert is_valid_encoding("a") is False
    assert is_valid_encoding("1a1") is False

    # Rule: process_line for E and D
    assert process_line("E aaab") == "3a1b"
    assert process_line("E ") == ""
    assert process_line("D 3a1b") == "aaab"
    assert process_line("D 0a") == "ERR"
    assert process_line("D 2a2a") == "aaaa"
    assert process_line("D ") == ""
    assert process_line("E") is None
    assert process_line("X abc") is None
    assert process_line("Eabc") is None


def main():
    out_lines = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if line == "":
            continue
        res = process_line(line)
        if res is None:
            continue
        out_lines.append(res)
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
