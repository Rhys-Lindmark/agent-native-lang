import sys
from math import gcd


def parse_int_line(line):
    """Return (True, value) if line is a valid integer line, else (False, None)."""
    if line == "":
        return (False, None)
    s = line
    if s[0] == "-":
        digits = s[1:]
        if not digits:
            return (False, None)
        if not digits.isascii() or not digits.isdigit():
            return (False, None)
        # strip leading zeros
        stripped = digits.lstrip("0")
        if stripped == "":
            value = 0
        else:
            if len(stripped) > 10:
                return (False, None)
            value = int(stripped)
        if value > 1000000000:
            return (False, None)
        return (True, -value)
    else:
        if not s.isascii() or not s.isdigit():
            return (False, None)
        stripped = s.lstrip("0")
        if stripped == "":
            value = 0
        else:
            if len(stripped) > 10:
                return (False, None)
            value = int(stripped)
        if value > 1000000000:
            return (False, None)
        return (True, value)


def process(lines):
    """Process a list of lines (without trailing newlines). Return output string."""
    values = []
    for idx, line in enumerate(lines, start=1):
        if line == "":
            continue
        ok, val = parse_int_line(line)
        if not ok:
            return f"ERR {idx}"
        values.append(val)

    if not values:
        return "EMPTY"

    total = sum(values)
    mn = min(values)
    mx = max(values)
    sorted_vals = sorted(values)
    count = len(sorted_vals)
    median = sorted_vals[(count - 1) // 2]

    g = gcd(abs(total), count)
    p = total // g
    q = count // g
    if q < 0:
        p = -p
        q = -q

    return (
        f"sum {total}\n"
        f"min {mn} max {mx}\n"
        f"median {median}\n"
        f"mean {p}/{q}"
    )


def selftest():
    # Example 1
    assert process(["3", "-1", "", "4"]) == (
        "sum 6\nmin -1 max 4\nmedian 3\nmean 2/1"
    )
    # Example 2
    assert process(["1", "2", "x"]) == "ERR 3"
    # Empty input -> EMPTY
    assert process([]) == "EMPTY"
    # Only empty lines -> EMPTY
    assert process(["", "", ""]) == "EMPTY"
    # Leading zeros allowed
    assert process(["007"]) == "sum 7\nmin 7 max 7\nmedian 7\nmean 7/1"
    # Negative zero
    assert process(["-0"]) == "sum 0\nmin 0 max 0\nmedian 0\nmean 0/1"
    # Invalid: plus sign
    assert process(["+5"]) == "ERR 1"
    # Invalid: spaces
    assert process(["   "]) == "ERR 1"
    # Invalid: float
    assert process(["1.0"]) == "ERR 1"
    # Invalid: out of range
    assert process(["1000000001"]) == "ERR 1"
    assert process(["-1000000001"]) == "ERR 1"
    # Boundary values valid
    assert process(["1000000000", "-1000000000"]) == (
        "sum 0\nmin -1000000000 max 1000000000\nmedian -1000000000\nmean 0/1"
    )
    # Out of range with many leading zeros
    assert process(["00000000001000000001"]) == "ERR 1"
    # Line numbering counts empty lines
    assert process(["", "1", "", "bad"]) == "ERR 4"
    # Lower median with even count
    assert process(["1", "2", "3", "4"]) == (
        "sum 10\nmin 1 max 4\nmedian 2\nmean 5/2"
    )
    # Negative mean reduced fraction
    assert process(["-1", "-2"]) == (
        "sum -3\nmin -2 max -1\nmedian -2\nmean -3/2"
    )
    # Mean reduction
    assert process(["1", "1", "1"]) == (
        "sum 3\nmin 1 max 1\nmedian 1\nmean 1/1"
    )
    # Single element
    assert process(["-5"]) == "sum -5\nmin -5 max -5\nmedian -5\nmean -5/1"
    # Empty line is skipped, not invalid
    assert process(["", "5", ""]) == "sum 5\nmin 5 max 5\nmedian 5\nmean 5/1"
    # Invalid: lone minus
    assert process(["-"]) == "ERR 1"
    # Invalid: trailing space
    assert process(["5 "]) == "ERR 1"


def main():
    data = sys.stdin.read()
    if data == "":
        lines = []
    else:
        lines = data.split("\n")
        # If input ends with newline, split produces trailing empty string;
        # that trailing empty string is not a real line.
        if data.endswith("\n"):
            lines = lines[:-1]
    # Note: empty lines in the middle are real lines; trailing newline is not a line.
    out = process(lines)
    sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
