import datetime
import re
import sys

MIN_ORD = datetime.date(1, 1, 1).toordinal()
MAX_ORD = datetime.date(9999, 12, 31).toordinal()

DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
INT_RE = re.compile(r"(-?)([0-9]+)\Z")

DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def parse_date(tok):
    """Return the proleptic Gregorian ordinal for a strict YYYY-MM-DD token, or None."""
    if not DATE_RE.match(tok):
        return None
    y = int(tok[0:4])
    m = int(tok[5:7])
    d = int(tok[8:10])
    if y < 1:
        return None
    try:
        return datetime.date(y, m, d).toordinal()
    except ValueError:
        return None


def parse_int(tok):
    """Return an int for an optionally negative integer token, or None."""
    mo = INT_RE.match(tok)
    if not mo:
        return None
    sign, digits = mo.group(1), mo.group(2)
    digits = digits.lstrip("0") or "0"
    # Any magnitude beyond ~4 million days is out of range anyway.
    if len(digits) > 20:
        return "OVERFLOW"
    value = int(digits)
    return -value if sign else value


def solve(line):
    toks = line.split(" ")

    if len(toks) == 2 and toks[0] == "weekday":
        o = parse_date(toks[1])
        if o is None:
            return "ERR"
        return DAYS[datetime.date.fromordinal(o).weekday()]

    if len(toks) != 3:
        return "ERR"

    a, op, b = toks
    o1 = parse_date(a)
    if o1 is None:
        return "ERR"

    if op == "+":
        n = parse_int(b)
        if n is None or n == "OVERFLOW":
            return "ERR"
        r = o1 + n
        if r < MIN_ORD or r > MAX_ORD:
            return "ERR"
        return datetime.date.fromordinal(r).isoformat()

    if op == "-":
        o2 = parse_date(b)
        if o2 is None:
            return "ERR"
        return str(o1 - o2)

    return "ERR"


def main():
    data = sys.stdin.read()
    out = []
    for line in data.split("\n"):
        if line.endswith("\r"):
            line = line[:-1]
        if line.strip() == "":
            continue
        out.append(solve(line))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
