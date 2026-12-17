import sys


def encode(s: str) -> str:
    if not s:
        return ""
    out = []
    cur = s[0]
    cnt = 1
    for ch in s[1:]:
        if ch == cur:
            cnt += 1
        else:
            out.append(str(cnt))
            out.append(cur)
            cur = ch
            cnt = 1
    out.append(str(cnt))
    out.append(cur)
    return "".join(out)


def decode(s: str) -> str:
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        if not s[i].isdigit():
            return None
        start = i
        while i < n and s[i].isdigit():
            i += 1
        numstr = s[start:i]
        if numstr[0] == '0':
            return None
        if i >= n:
            return None
        ch = s[i]
        if not (('A' <= ch <= 'Z') or ('a' <= ch <= 'z')):
            return None
        i += 1
        out.append(ch * int(numstr))
    return "".join(out)


def process_line(line: str):
    if line == "":
        return None
    if len(line) >= 2 and line[1] == ' ' and line[0] in ('E', 'D'):
        cmd = line[0]
        rest = line[2:]
        if cmd == 'E':
            return encode(rest)
        else:
            r = decode(rest)
            return "ERR" if r is None else r
    return None


def selftest():
    # Encoding basics
    assert encode("") == ""
    assert encode("a") == "1a"
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("aAaA") == "1a1A1a1A"
    assert encode("aabbbcc") == "2a3b2c"
    assert encode("abc") == "1a1b1c"

    # Decoding basics
    assert decode("") == ""
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("1a") == "a"
    assert decode("2a2a") == "aaaa"
    assert decode("1a1b1c") == "abc"
    assert decode("10a") == "a" * 10

    # Decoding invalid
    assert decode("0a") is None
    assert decode("00a") is None
    assert decode("01a") is None
    assert decode("a") is None
    assert decode("1") is None
    assert decode("1A2") is None
    assert decode("1a2") is None
    assert decode("1a0b") is None
    assert decode("1a 2b") is None
    assert decode("1a1") is None
    assert decode("1a-") is None
    assert decode("-1a") is None
    assert decode("+1a") is None
    assert decode("1a2b3") is None
    assert decode("1a2b3c4") is None
    assert decode("999a") == "a" * 999

    # Line processing
    assert process_line("") is None
    assert process_line("E aaab") == "3a1b"
    assert process_line("D 3a1b") == "aaab"
    assert process_line("D 0a") == "ERR"
    assert process_line("E ") == ""
    assert process_line("D ") == ""
    assert process_line("E") is None
    assert process_line("X abc") is None
    assert process_line("Exabc") is None
    assert process_line("E  a") == "2 a"  # rest is " a" -> space isn't a letter, but encode doesn't validate
    # Note: encode is only called on valid letter strings per task; above just checks rest extraction.


def main():
    data = sys.stdin.read().splitlines()
    out_lines = []
    for line in data:
        res = process_line(line)
        if res is not None:
            out_lines.append(res)
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
