import sys


def process(commands):
    accounts = {}
    out = []

    for line in commands:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]

        if cmd == "OPEN":
            name = parts[1]
            if name in accounts:
                out.append("ERR exists")
            else:
                accounts[name] = 0
                out.append("OK")

        elif cmd == "DEPOSIT":
            name = parts[1]
            amt = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
            elif not is_positive_int(amt):
                out.append("ERR amount")
            else:
                accounts[name] += int(amt)
                out.append("OK")

        elif cmd == "WITHDRAW":
            name = parts[1]
            amt = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
            elif not is_positive_int(amt):
                out.append("ERR amount")
            elif int(amt) > accounts[name]:
                out.append("ERR insufficient")
            else:
                accounts[name] -= int(amt)
                out.append("OK")

        elif cmd == "TRANSFER":
            src = parts[1]
            dst = parts[2]
            amt = parts[3]
            if src not in accounts or dst not in accounts:
                out.append("ERR unknown")
            elif src == dst:
                out.append("ERR self")
            elif not is_positive_int(amt):
                out.append("ERR amount")
            elif int(amt) > accounts[src]:
                out.append("ERR insufficient")
            else:
                accounts[src] -= int(amt)
                accounts[dst] += int(amt)
                out.append("OK")

        elif cmd == "BALANCE":
            name = parts[1]
            if name not in accounts:
                out.append("ERR unknown")
            else:
                out.append(str(accounts[name]))

    total = sum(accounts.values())
    out.append(f"TOTAL {total}")
    return out


def is_positive_int(s):
    if not s:
        return False
    if s[0] == '-':
        return False
    if s[0] == '+':
        s = s[1:]
        if not s:
            return False
    return s.isdigit() and int(s) > 0


def selftest():
    # OPEN creates account
    r = process(["OPEN a"])
    assert r == ["OK", "TOTAL 0"], r

    # OPEN duplicate -> ERR exists
    r = process(["OPEN a", "OPEN a"])
    assert r == ["OK", "ERR exists", "TOTAL 0"], r

    # DEPOSIT unknown
    r = process(["DEPOSIT a 10"])
    assert r == ["ERR unknown", "TOTAL 0"], r

    # DEPOSIT works
    r = process(["OPEN a", "DEPOSIT a 10", "BALANCE a"])
    assert r == ["OK", "OK", "10", "TOTAL 10"], r

    # DEPOSIT amount invalid (zero, negative, non-int)
    r = process(["OPEN a", "DEPOSIT a 0", "DEPOSIT a -5", "DEPOSIT a x"])
    assert r == ["OK", "ERR amount", "ERR amount", "ERR amount", "TOTAL 0"], r

    # WITHDRAW unknown
    r = process(["WITHDRAW a 5"])
    assert r == ["ERR unknown", "TOTAL 0"], r

    # WITHDRAW insufficient
    r = process(["OPEN a", "WITHDRAW a 5"])
    assert r == ["OK", "ERR insufficient", "TOTAL 0"], r

    # WITHDRAW ok
    r = process(["OPEN a", "DEPOSIT a 10", "WITHDRAW a 3", "BALANCE a"])
    assert r == ["OK", "OK", "OK", "7", "TOTAL 7"], r

    # TRANSFER unknown (src)
    r = process(["OPEN b", "TRANSFER a b 1"])
    assert r == ["OK", "ERR unknown", "TOTAL 0"], r

    # TRANSFER unknown (dst)
    r = process(["OPEN a", "TRANSFER a b 1"])
    assert r == ["OK", "ERR unknown", "TOTAL 0"], r

    # TRANSFER self
    r = process(["OPEN a", "DEPOSIT a 5", "TRANSFER a a 1"])
    assert r == ["OK", "OK", "ERR self", "TOTAL 5"], r

    # TRANSFER amount invalid
    r = process(["OPEN a", "OPEN b", "DEPOSIT a 5", "TRANSFER a b 0"])
    assert r == ["OK", "OK", "OK", "ERR amount", "TOTAL 5"], r

    # TRANSFER insufficient
    r = process(["OPEN a", "OPEN b", "DEPOSIT a 5", "TRANSFER a b 6"])
    assert r == ["OK", "OK", "OK", "ERR insufficient", "TOTAL 5"], r

    # TRANSFER ok
    r = process(["OPEN a", "OPEN b", "DEPOSIT a 10", "TRANSFER a b 4",
                 "BALANCE a", "BALANCE b"])
    assert r == ["OK", "OK", "OK", "OK", "6", "4", "TOTAL 10"], r

    # BALANCE unknown
    r = process(["BALANCE a"])
    assert r == ["ERR unknown", "TOTAL 0"], r

    # blank lines ignored
    r = process(["", "OPEN a", "   ", "BALANCE a"])
    assert r == ["OK", "0", "TOTAL 0"], r

    # failed command changes nothing (insufficient then balance)
    r = process(["OPEN a", "DEPOSIT a 5", "WITHDRAW a 10", "BALANCE a"])
    assert r == ["OK", "OK", "ERR insufficient", "5", "TOTAL 5"], r

    # example from task
    r = process([
        "OPEN a", "OPEN b", "DEPOSIT a 100", "TRANSFER a b 30",
        "BALANCE b", "WITHDRAW b 50",
    ])
    assert r == ["OK", "OK", "OK", "OK", "30", "ERR insufficient", "TOTAL 100"], r

    # is_positive_int checks
    assert is_positive_int("1")
    assert is_positive_int("100")
    assert not is_positive_int("0")
    assert not is_positive_int("-1")
    assert not is_positive_int("abc")
    assert not is_positive_int("")
    assert not is_positive_int("1.5")


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    results = process(data)
    sys.stdout.write("\n".join(results) + "\n")
