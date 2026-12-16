import sys


def parse_amt(s):
    try:
        return int(s)
    except ValueError:
        return None


def main():
    acc = {}
    out = []
    for line in sys.stdin.read().split("\n"):
        t = line.split()
        if not t:
            continue
        c = t[0]
        if c == "OPEN" and len(t) >= 2:
            if t[1] in acc:
                out.append("ERR exists")
            else:
                acc[t[1]] = 0
                out.append("OK")
        elif c == "BALANCE" and len(t) >= 2:
            if t[1] not in acc:
                out.append("ERR unknown")
            else:
                out.append(str(acc[t[1]]))
        elif c in ("DEPOSIT", "WITHDRAW") and len(t) >= 3:
            n = t[1]
            if n not in acc:
                out.append("ERR unknown")
                continue
            a = parse_amt(t[2])
            if a is None or a <= 0:
                out.append("ERR amount")
            elif c == "DEPOSIT":
                acc[n] += a
                out.append("OK")
            elif a > acc[n]:
                out.append("ERR insufficient")
            else:
                acc[n] -= a
                out.append("OK")
        elif c == "TRANSFER" and len(t) >= 4:
            f, to = t[1], t[2]
            if f not in acc or to not in acc:
                out.append("ERR unknown")
                continue
            if f == to:
                out.append("ERR self")
                continue
            a = parse_amt(t[3])
            if a is None or a <= 0:
                out.append("ERR amount")
            elif a > acc[f]:
                out.append("ERR insufficient")
            else:
                acc[f] -= a
                acc[to] += a
                out.append("OK")
        else:
            out.append("ERR unknown")
    out.append("TOTAL %d" % sum(acc.values()))
    sys.stdout.write("\n".join(out) + "\n")


main()
