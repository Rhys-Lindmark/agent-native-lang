import sys


def encode(s: str) -> str:
    """Run-length encode s. Assumes s contains only ASCII letters."""
    if s == "":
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
    """Decode a run-length encoding. Returns None if invalid."""
    result = []
    i = 0
    n = len(s)
    while i < n:
        # Parse count
        j = i
        while j < n and s[j].isdigit() and s[j] in "0123456789":
            j += 1
        if j == i:
            return None  # no digits
        count_str = s[i:j]
        # No leading zeros
        if count_str[0] == "0":
            return None
        # Need a letter next
        if j >= n:
            return None
        letter = s[j]
        if not (("a" <= letter <= "z") or ("A" <= letter <= "Z")):
            return None
        count = int(count_str)
        if count < 1:
            return None
        result.append(letter * count)
        i = j + 1
    return "".join(result)


def process_line(line: str) -> str:
    """Process a single input line (without trailing newline). Returns output or None to skip."""
    if line == "":
        return None
    if len(line) < 2 or line[1] != " ":
        # Not a valid command format; but task says each input line is E <s> or D <s>.
        # Treat as invalid command? For safety, return ERR for D-like? We'll just handle
        # strictly: if it doesn't match, skip? Better: treat as invalid -> ERR.
        return "ERR"
    cmd = line[0]
    s = line[2:]
    if cmd == "E":
        return encode(s)
    elif cmd == "D":
        r = decode(s)
        return "ERR" if r is None else r
    else:
        return "ERR"


def selftest() -> None:
    # Encode rules
    assert encode("") == ""
    assert encode("aaab") == "3a1b"
    assert encode("zzzzzzzzzzzz") == "12z"
    assert encode("a") == "1a"
    assert encode("abc") == "1a1b1c"
    assert encode("aabbcc") == "2a2b2c"
    assert encode("AaaA") == "1A2a1A"

    # Decode rules
    assert decode("3a1b") == "aaab"
    assert decode("12z") == "z" * 12
    assert decode("") == ""
    assert decode("2a2a") == "aaaa"
    assert decode("1a") == "a"
    assert decode("10a") == "a" * 10
    assert decode("2A2a") == "AAaa"

    # Invalid decodes
    assert decode("0a") is None
    assert decode("00a") is None
    assert decode("01a") is None
    assert decode("a") is None
    assert decode("1") is None
    assert decode("1ab") is None
    assert decode("2") is None
    assert decode("-1a") is None
    assert decode("1 a") is None
    assert decode("1!") is None
    assert decode("3a1") is None
    assert decode("1a0b") is None

    # process_line behavior
    assert process_line("") is None
    assert process_line("E aaab") == "3a1b"
    assert process_line("D 3a1b") == "aaab"
    assert process_line("D 0a") == "ERR"
    assert process_line("E ") == ""
    assert process_line("D ") == ""
    assert process_line("X foo") == "ERR"


def main() -> None:
    selftest()
    out_lines = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        # Handle possible \r\n
        if line.endswith("\r"):
            line = line[:-1]
        res = process_line(line)
        if res is not None:
            out_lines.append(res)
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
