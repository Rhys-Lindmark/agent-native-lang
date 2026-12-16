import sys
from datetime import date

MIN_DATE = date(1, 1, 1)
MAX_DATE = date(9999, 12, 31)
MIN_ORD = MIN_DATE.toordinal()
MAX_ORD = MAX_DATE.toordinal()

WEEKDAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]


def parse_date(s):
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    y, m, d = s[0:4], s[5:7], s[8:10]
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return None
    yi, mi, di = int(y), int(m), int(d)
    if yi < 1 or yi > 9999 or mi < 1 or mi > 12 or di < 1 or di > 31:
        return None
    try:
        return date(yi, mi, di)
    except ValueError:
        return None


def format_date(dt):
    return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"


def parse_int(s):
    # optional leading '-' followed by digits; no '+' sign, no leading zeros
    # requirement? Task says "integer (may be negative)". Accept standard ints.
    if not s:
        return None
    body = s[1:] if s[0] == '-' else s
    if not body or not body.isdigit():
        return None
    try:
        return int(s)
    except ValueError:
        return None


def handle_line(line):
    # Tokens separated by single spaces; no leading/trailing spaces allowed
    if line == "":
        return None
    if line != line.strip():
        return "ERR"
    if "  " in line:
        return "ERR"
    tokens = line.split(" ")
    if len(tokens) == 3 and tokens[1] == "+":
        d = parse_date(tokens[0])
        n = parse_int(tokens[2])
        if d is None or n is None:
            return "ERR"
        ordv = d.toordinal() + n
        if ordv < MIN_ORD or ordv > MAX_ORD:
            return "ERR"
        return format_date(date.fromordinal(ordv))
    elif len(tokens) == 3 and tokens[1] == "-":
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(d1.toordinal() - d2.toordinal())
    elif len(tokens) == 2 and tokens[0] == "weekday":
        d = parse_date(tokens[1])
        if d is None:
            return "ERR"
        return WEEKDAYS[d.weekday()]
    else:
        return "ERR"


def main():
    out = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if line.strip() == "":
            continue
        out.append(handle_line(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
