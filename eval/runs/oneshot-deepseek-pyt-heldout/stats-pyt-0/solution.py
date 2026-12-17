import sys
from math import gcd


def parse_line(line: str):
    """Return (True, value) for a valid integer line, or (False, None) if invalid."""
    if line == "":
        return (True, None)
    if line == "-":
        return (False, None)
    s = line
    if s[0] == "-":
        digits = s[1:]
        if digits == "":
            return (False, None)
    else:
        digits = s
    if not digits.isdigit():
        return (False, None)
    # isdigit() accepts unicode digits; ensure ASCII decimal digits only
    for ch in digits:
        if ch < "0" or ch > "9":
            return (False, None)
    v = int(s)
    if v < -1000000000 or v > 1000000000:
        return (False, None)
    return (True, v)


def compute_stats(values):
    """Return dict with sum, min, max, median, mean_num, mean_den."""
    n = len(values)
    total = sum(values)
    lo = min(values)
    hi = max(values)
    s = sorted(values)
    median = s[(n - 1) // 2]
    g = gcd(abs(total), n)
    mean_num = total // g
    mean_den = n // g
    return {
        "sum": total,
        "min": lo,
        "max": hi,
        "median": median,
        "mean_num": mean_num,
        "mean_den": mean_den,
    }


def process(lines):
    """Process list of line strings (without newlines). Return output string."""
    values = []
    for idx, line in enumerate(lines, start=1):
        ok, v = parse_line(line)
        if not ok:
            return f"ERR {idx}"
        if v is not None:
            values.append(v)
    if not values:
        return "EMPTY"
    st = compute_stats(values)
    return (
        f"sum {st['sum']}\n"
        f"min {st['min']} max {st['max']}\n"
        f"median {st['median']}\n"
        f"mean {st['mean_num']}/{st['mean_den']}"
    )


def selftest():
    # empty line skipped
    assert parse_line("") == (True, None)
    assert parse_line("0") == (True, 0)
    assert parse_line("-0") == (True, 0)
    assert parse_line("007") == (True, 7)
    assert parse_line("-007") == (True, -7)
    assert parse_line("1000000000") == (True, 1000000000)
    assert parse_line("-1000000000") == (True, -1000000000)
    # invalid
    assert parse_line("1000000001") == (False, None)
    assert parse_line("-1000000001") == (False, None)
    assert parse_line("+5") == (False, None)
    assert parse_line("1.0") == (False, None)
    assert parse_line(" ") == (False, None)
    assert parse_line("-") == (False, None)
    assert parse_line("12a") == (False, None)
    assert parse_line("1 2") == (False, None)

    # examples
    assert process(["3", "-1", "", "4"]) == (
        "sum 6\nmin -1 max 4\nmedian 3\nmean 2/1"
    )
    assert process(["1", "2", "x"]) == "ERR 3"

    # ERR counts empty lines too
    assert process(["", "abc"]) == "ERR 2"
    assert process(["", ""]) == "EMPTY"
    assert process([]) == "EMPTY"

    # lower median
    assert process(["1", "2"]) == (
        "sum 3\nmin 1 max 2\nmedian 1\nmean 3/2"
    )
    assert process(["5"]) == (
        "sum 5\nmin 5 max 5\nmedian 5\nmean 5/1"
    )
    assert process(["0"]) == (
        "sum 0\nmin 0 max 0\nmedian 0\nmean 0/1"
    )
    # negative mean sign on numerator
    assert process(["-1", "-2"]) == (
        "sum -3\nmin -2 max -1\nmedian -2\nmean -3/2"
    )
    assert process(["-3", "0"]) == (
        "sum -3\nmin -3 max 0\nmedian -3\nmean -3/2"
    )
    # reduction
    assert process(["2", "4"]) == (
        "sum 6\nmin 2 max 4\nmedian 2\nmean 3/1"
    )
    assert process(["-2", "-4"]) == (
        "sum -6\nmin -4 max -2\nmedian -4\nmean -3/1"
    )
    # median 5 elements
    assert process(["5", "1", "3", "2", "4"]) == (
        "sum 15\nmin 1 max 5\nmedian 3\nmean 3/1"
    )
    # 4 elements lower median
    assert process(["10", "20", "30", "40"]) == (
        "sum 100\nmin 10 max 40\nmedian 20\nmean 25/1"
    )


def main():
    data = sys.stdin.read()
    if data == "":
        lines = []
    else:
        lines = data.split("\n")
        if lines and lines[-1] == "":
            # trailing newline: the final empty element is not a line
            lines.pop()
    out = process(lines)
    sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
