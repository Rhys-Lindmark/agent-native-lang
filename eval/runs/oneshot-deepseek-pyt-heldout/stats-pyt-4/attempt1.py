import sys
from math import gcd


def parse_line(line):
    """
    Returns (True, value) if line is a valid integer line,
    or (False, None) if invalid.
    """
    if line == "":
        return (True, None)  # empty, skip

    s = line
    if s[0] == '-':
        digits = s[1:]
        if not digits:
            return (False, None)
        neg = True
    else:
        digits = s
        neg = False

    if not digits.isdigit():
        return (False, None)

    # isdigit accepts some unicode digits; restrict to ASCII
    for ch in digits:
        if ch < '0' or ch > '9':
            return (False, None)

    value = int(s)
    if value < -1000000000 or value > 1000000000:
        return (False, None)
    return (True, value)


def process(lines):
    """
    lines: list of strings (without newline).
    Returns the output string (without trailing newline).
    """
    values = []
    for idx, line in enumerate(lines, start=1):
        ok, val = parse_line(line)
        if not ok:
            return "ERR " + str(idx)
        if val is not None:
            values.append(val)

    if not values:
        return "EMPTY"

    total = sum(values)
    mn = min(values)
    mx = max(values)

    sv = sorted(values)
    n = len(sv)
    median = sv[(n - 1) // 2]

    p = total
    q = n
    g = gcd(abs(p), q)
    p //= g
    q //= g
    if q < 0:
        p = -p
        q = -q

    return (
        "sum " + str(total) + "\n"
        "min " + str(mn) + " max " + str(mx) + "\n"
        "median " + str(median) + "\n"
        "mean " + str(p) + "/" + str(q)
    )


def selftest():
    # parse_line rules
    assert parse_line("") == (True, None)
    assert parse_line("0") == (True, 0)
    assert parse_line("-0") == (True, 0)
    assert parse_line("007") == (True, 7)
    assert parse_line("-007") == (True, -7)
    assert parse_line("1000000000") == (True, 1000000000)
    assert parse_line("-1000000000") == (True, -1000000000)
    assert parse_line("1000000001") == (False, None)
    assert parse_line("-1000000001") == (False, None)
    assert parse_line("+5") == (False, None)
    assert parse_line("1.0") == (False, None)
    assert parse_line(" 5") == (False, None)
    assert parse_line("5 ") == (False, None)
    assert parse_line("   ") == (False, None)
    assert parse_line("-") == (False, None)
    assert parse_line("abc") == (False, None)
    assert parse_line("1a") == (False, None)

    # example 1
    out = process(["3", "-1", "", "4"])
    assert out == "sum 6\nmin -1 max 4\nmedian 3\nmean 2/1", out

    # example 2
    out = process(["1", "2", "x"])
    assert out == "ERR 3", out

    # empty input -> EMPTY
    assert process([]) == "EMPTY"
    assert process(["", ""]) == "EMPTY"

    # ERR counts empty lines too
    assert process(["", "bad"]) == "ERR 2"

    # first invalid line reported
    assert process(["1", "x", "y"]) == "ERR 2"

    # single value
    assert process(["5"]) == "sum 5\nmin 5 max 5\nmedian 5\nmean 5/1"

    # negative mean reduction
    assert process(["-3", "-2"]) == "sum -5\nmin -3 max -2\nmedian -3\nmean -5/2"

    # lower median with even count
    assert process(["4", "1", "3", "2"]) == "sum 10\nmin 1 max 4\nmedian 2\nmean 5/2"

    # zero mean
    assert process(["-1", "1"]) == "sum 0\nmin -1 max 1\nmedian -1\nmean 0/1"

    # leading zeros valid
    assert process(["007", "-0003"]) == "sum 4\nmin -3 max 7\nmedian -3\nmean 2/1"

    # out of range invalid
    assert process(["1000000001"]) == "ERR 1"

    # median lower with odd count
    assert process(["10", "20", "30"]) == "sum 60\nmin 10 max 30\nmedian 20\nmean 20/1"


def main():
    data = sys.stdin.read()
    if data == "":
        lines = []
    else:
        lines = data.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
    sys.stdout.write(process(lines))
    sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
