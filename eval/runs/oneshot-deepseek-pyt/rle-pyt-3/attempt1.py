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
        if not s[i].isdigit():
            return None
        j = i
        while j < n and s[j].isdigit():
            j += 1
        num_str = s[i:j]
        # no leading zeros
        if len(num_str) > 1 and num_str[0] == '0':
            return None
        count = int(num_str)
        if count < 1:
            return None
        if j >= n:
            return None
        ch = s[j]
        if not (('a' <= ch <= 'z') or ('A' <= ch <= 'Z')):
            return None
        out.append(ch * count)
        i = j + 1
    return "".join(out)


def process_line(line: str) -> str:
    # line includes the command letter, space, and rest
    # caller ensures line is not empty
    cmd = line[0]
    # line[1] should be space
    rest = line[2:] if len(line) >= 2 else ""
    if cmd == 'E':
        return encode(rest)
    elif cmd == 'D':
        res = decode(rest)
        return "ERR" if res is None else res
    else:
        # shouldn't happen per spec
        return "ERR"


def selftest():
    # encode tests
    assert encode("") == ""
    assert encode("a") == "1a"
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("aAbB") == "1a1A1b1B"
    assert encode("aaaAAAaaa") == "3a3A3a"
    # decode tests
    assert decode("") == ""
    assert decode("1a") == "a"
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("2a2a") == "aaaa"
    assert decode("1a1A1b1B") == "aAbB"
    assert decode("0a") is None
    assert decode("00a") is None
    assert decode("01a") is None
    assert decode("2") is None
    assert decode("a") is None
    assert decode("2ab") is None
    assert decode("2a3") is None
    assert decode("2a!") is None
    assert decode("-1a") is None
    assert decode("1a2") is None
    # round trip
    for t in ["", "a", "aaab", "zzzzzzzzzzzz", "aAbB", "aaaAAAaaa", "abcXYZ"]:
        if t:
            assert decode(encode(t)) == t


if __name__ == "__main__":
    selftest()
    out_lines = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if line == "":
            continue
        out_lines.append(process_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")
