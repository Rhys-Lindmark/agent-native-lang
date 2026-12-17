import sys
from math import gcd


def parse_line(line):
    """Return (True, value) if line is a valid integer per rules, else (False, None)."""
    s = line
    if len(s) == 0:
        return (False, None)  # empty lines are skipped, not integers
    # must be optional '-' followed by 1+ digits
    if s[0] == '-':
        digits = s[1:]
        if len(digits) == 0:
            return (False, None)
    else:
        digits = s
    for ch in digits:
        if ch < '0' or ch > '9':
            return (False, None)
    # leading zeros allowed; convert
    try:
        v = int(s)
    except ValueError:
        return (False, None)
    if v < -1000000000 or v > 1000000000:
        return (False, None)
    return (True, v)


def process(lines):
    """lines: list of strings (without trailing newline). Returns output string."""
    values = []
    for idx, line in enumerate(lines, start=1):
        if line == "":
            continue
        ok, v = parse_line(line)
        if not ok:
            return "ERR %d" % idx
        values.append(v)
    if not values:
        return "EMPTY"
    total = sum(values)
    mn = min(values)
    mx = max(values)
    sv = sorted(values)
    n = len(sv)
    median = sv[(n - 1) // 2]
    # mean = total / n reduced
    p = total
    q = n
    g = gcd(abs(p), q)
    p //= g
    q //= g
    if q < 0:
        p = -p
        q = -q
    out = []
    out.append("sum %d" % total)
    out.append("min %d max %d" % (mn, mx))
    out.append("median %d" % median)
    out.append("mean %d/%d" % (p, q))
    return "\n".join(out)


def run_stdin():
    data = sys.stdin.read()
    # split into lines, handling last line without newline
    if data == "":
        lines = []
    else:
        # splitlines handles trailing newline correctly
        lines = data.split("\n")
        # If data ends with '\n', last element is '' representing nothing after it
        if lines and lines[-1] == "":
            lines.pop()
    sys.stdout.write(process(lines) + "\n")


def selftest():
    # Rule: empty lines are skipped
    assert process(["3", "", "-1", "", "4"]) == "sum 6\nmin -1 max 4\nmedian 3\nmean 2/1"
    # Rule: invalid line reports 1-based index counting every line including empty
    assert process(["1", "2", "x"]) == "ERR 3"
    assert process(["", "", "bad"]) == "ERR 3"
    # Rule: line of only spaces is invalid
    assert process(["   "]) == "ERR 1"
    # Rule: '+5' invalid
    assert process(["+5"]) == "ERR 1"
    # Rule: '1.0' invalid
    assert process(["1.0"]) == "ERR 1"
    # Rule: out of range invalid
    assert process(["1000000001"]) == "ERR 1"
    assert process(["-1000000001"]) == "ERR 1"
    # Rule: boundary values valid
    assert process(["1000000000", "-1000000000"]) == "sum 0\nmin -1000000000 max 1000000000\nmedian -1000000000\nmean 0/1"
    # Rule: leading zeros allowed
    assert process(["007", "-000", "0001"]) == "sum 8\nmin 0 max 7\nmedian 1\nmean 8/3"
    # Rule: no integers -> EMPTY
    assert process([]) == "EMPTY"
    assert process(["", "", ""]) == "EMPTY"
    # Rule: lower median
    assert process(["1", "2", "3", "4"]) == "sum 10\nmin 1 max 4\nmedian 2\nmean 5/2"
    assert process(["4", "3", "2", "1"]) == "sum 10\nmin 1 max 4\nmedian 2\nmean 5/2"
    # Rule: median single
    assert process(["5"]) == "sum 5\nmin 5 max 5\nmedian 5\nmean 5/1"
    # Rule: mean reduction and sign on p
    assert process(["-3", "-2"]) == "sum -5\nmin -3 max -2\nmedian -3\nmean -5/2"
    assert process(["-1", "2"]) == "sum 1\nmin -1 max 2\nmedian -1\nmean 1/2"
    assert process(["3", "-3"]) == "sum 0\nmin -3 max 3\nmedian -3\nmean 0/1"
    # Rule: '-' alone invalid
    assert process(["-"]) == "ERR 1"
    # Rule: empty string alone is skipped, so EMPTY
    assert process([""]) == "EMPTY"
    # Rule: negative zero parses to 0
    assert process(["-0"]) == "sum 0\nmin 0 max 0\nmedian 0\nmean 0/1"
    # Rule: first invalid line index is reported even if later lines valid
    assert process(["1", "abc", "3"]) == "ERR 2"
    # Rule: spaces inside number invalid
    assert process(["1 2"]) == "ERR 1"
    # Rule: very large digit string out of range
    assert process(["9" * 50]) == "ERR 1"


if __name__ == "__main__":
    run_stdin()
