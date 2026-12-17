import sys
import math


def parse_line(line):
    """Return int value if line is valid, else None."""
    if line == "":
        return None  # empty -> skip, not invalid
    s = line
    if s.startswith("-"):
        digits = s[1:]
        if digits == "":
            return None  # invalid
        if not digits.isdigit():
            return None
        # isdigit accepts unicode digits; restrict to ASCII
        if not all('0' <= c <= '9' for c in digits):
            return None
        v = -int(digits)
    else:
        if not s.isdigit():
            return None
        if not all('0' <= c <= '9' for c in s):
            return None
        v = int(s)
    if v < -1000000000 or v > 1000000000:
        return None
    return v


def process(lines):
    values = []
    for idx, raw in enumerate(lines, start=1):
        line = raw
        if line == "":
            continue
        v = parse_line(line)
        if v is None:
            return "ERR %d" % idx
        values.append(v)
    if not values:
        return "EMPTY"
    total = sum(values)
    mn = min(values)
    mx = max(values)
    sv = sorted(values)
    n = len(sv)
    med = sv[(n - 1) // 2]
    p = total
    q = n
    g = math.gcd(abs(p), q)
    p //= g
    q //= g
    return "sum %d\nmin %d max %d\nmedian %d\nmean %d/%d" % (total, mn, mx, med, p, q)


def run_io():
    data = sys.stdin.read()
    if data == "":
        lines = []
    else:
        lines = data.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
    out = process(lines)
    sys.stdout.write(out + "\n")


def selftest():
    # Rule: empty lines skipped
    assert process(["", "3", ""]) == "sum 3\nmin 3 max 3\nmedian 3\nmean 3/1"
    # Rule: optional minus followed by digits
    assert process(["-5"]) == "sum -5\nmin -5 max -5\nmedian -5\nmean -5/1"
    # Rule: leading zeros allowed
    assert process(["007"]) == "sum 7\nmin 7 max 7\nmedian 7\nmean 7/1"
    # Rule: no integers -> EMPTY
    assert process(["", ""]) == "EMPTY"
    assert process([]) == "EMPTY"
    # Rule: invalid formats
    assert process(["1", "+5"]) == "ERR 2"
    assert process(["1", "1.0"]) == "ERR 2"
    assert process(["1", " "]) == "ERR 2"
    assert process(["1", "-"]) == "ERR 2"
    assert process(["1", "--5"]) == "ERR 2"
    assert process(["1", "5 "]) == "ERR 2"
    # Rule: out of range
    assert process(["1000000001"]) == "ERR 1"
    assert process(["-1000000001"]) == "ERR 1"
    assert process(["1000000000"]) == "sum 1000000000\nmin 1000000000 max 1000000000\nmedian 1000000000\nmean 1000000000/1"
    # Rule: ERR counts empty lines too
    assert process(["", "", "x"]) == "ERR 3"
    # Rule: lower median
    assert process(["1", "2", "3", "4"]) == "sum 10\nmin 1 max 4\nmedian 2\nmean 5/2"
    assert process(["4", "1", "3", "2"]) == "sum 10\nmin 1 max 4\nmedian 2\nmean 5/2"
    # Rule: fraction reduction and sign on numerator
    assert process(["-3", "0"]) == "sum -3\nmin -3 max 0\nmedian -3\nmean -3/2"
    assert process(["0"]) == "sum 0\nmin 0 max 0\nmedian 0\nmean 0/1"
    assert process(["-1", "-1"]) == "sum -2\nmin -1 max -1\nmedian -1\nmean -1/1"
    # Rule: example 1
    assert process(["3", "-1", "", "4"]) == "sum 6\nmin -1 max 4\nmedian 3\nmean 2/1"
    # Rule: example 2
    assert process(["1", "2", "x"]) == "ERR 3"
    # parse_line direct checks
    assert parse_line("") is None
    assert parse_line("-0") == 0
    assert parse_line("-00") == 0
    assert parse_line("0") == 0
    assert parse_line("+5") is None
    assert parse_line("1.0") is None
    assert parse_line(" ") is None
    assert parse_line("-") is None
    assert parse_line("--1") is None
    assert parse_line("1 ") is None
    assert parse_line(" 1") is None
    assert parse_line("1000000001") is None
    assert parse_line("-1000000001") is None
    assert parse_line("1000000000") == 1000000000
    assert parse_line("-1000000000") == -1000000000
    assert parse_line("٣") is None  # non-ASCII digit rejected


if __name__ == "__main__":
    selftest()
    run_io()
