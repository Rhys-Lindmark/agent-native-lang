import sys


def process_commands(lines):
    accounts = {}
    out = []

    def is_positive_int(tok):
        try:
            v = int(tok)
        except (ValueError, TypeError):
            return None
        if v <= 0:
            return None
        return v

    for raw in lines:
        line = raw.strip()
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
            amt = is_positive_int(parts[2])
            if name not in accounts:
                out.append("ERR unknown")
            elif amt is None:
                out.append("ERR amount")
            else:
                accounts[name] += amt
                out.append("OK")

        elif cmd == "WITHDRAW":
            name = parts[1]
            amt = is_positive_int(parts[2])
            if name not in accounts:
                out.append("ERR unknown")
            elif amt is None:
                out.append("ERR amount")
            elif amt > accounts[name]:
                out.append("ERR insufficient")
            else:
                accounts[name] -= amt
                out.append("OK")

        elif cmd == "TRANSFER":
            src, dst = parts[1], parts[2]
            amt = is_positive_int(parts[3])
            if src not in accounts or dst not in accounts:
                out.append("ERR unknown")
            elif src == dst:
                out.append("ERR self")
            elif amt is None:
                out.append("ERR amount")
            elif amt > accounts[src]:
                out.append("ERR insufficient")
            else:
                accounts[src] -= amt
                accounts[dst] += amt
                out.append("OK")

        elif cmd == "BALANCE":
            name = parts[1]
            if name not in accounts:
                out.append("ERR unknown")
            else:
                out.append(str(accounts[name]))

    out.append("TOTAL " + str(sum(accounts.values())))
    return out


def selftest():
    # OPEN new
    r = process_commands(["OPEN a"])
    assert r == ["OK", "TOTAL 0"]
    # OPEN duplicate
    r = process_commands(["OPEN a", "OPEN a"])
    assert r == ["OK", "ERR exists", "TOTAL 0"]
    # DEPOSIT unknown
    r = process_commands(["DEPOSIT x 5"])
    assert r == ["ERR unknown", "TOTAL 0"]
    # DEPOSIT amount zero/negative/non-int
    r = process_commands(["OPEN a", "DEPOSIT a 0"])
    assert r == ["OK", "ERR amount", "TOTAL 0"]
    r = process_commands(["OPEN a", "DEPOSIT a -3"])
    assert r == ["OK", "ERR amount", "TOTAL 0"]
    r = process_commands(["OPEN a", "DEPOSIT a abc"])
    assert r == ["OK", "ERR amount", "TOTAL 0"]
    # DEPOSIT ok
    r = process_commands(["OPEN a", "DEPOSIT a 10"])
    assert r == ["OK", "OK", "TOTAL 10"]
    # WITHDRAW unknown
    r = process_commands(["WITHDRAW x 1"])
    assert r == ["ERR unknown", "TOTAL 0"]
    # WITHDRAW amount bad
    r = process_commands(["OPEN a", "WITHDRAW a 0"])
    assert r == ["OK", "ERR amount", "TOTAL 0"]
    # WITHDRAW insufficient
    r = process_commands(["OPEN a", "DEPOSIT a 5", "WITHDRAW a 6"])
    assert r == ["OK", "OK", "ERR insufficient", "TOTAL 5"]
    # WITHDRAW ok
    r = process_commands(["OPEN a", "DEPOSIT a 5", "WITHDRAW a 5"])
    assert r == ["OK", "OK", "OK", "TOTAL 0"]
    # TRANSFER unknown src or dst
    r = process_commands(["OPEN a", "TRANSFER a b 1"])
    assert r == ["OK", "ERR unknown", "TOTAL 0"]
    r = process_commands(["OPEN b", "TRANSFER a b 1"])
    assert r == ["OK", "ERR unknown", "TOTAL 0"]
    # TRANSFER self
    r = process_commands(["OPEN a", "DEPOSIT a 5", "TRANSFER a a 1"])
    assert r == ["OK", "OK", "ERR self", "TOTAL 5"]
    # TRANSFER amount bad
    r = process_commands(["OPEN a", "OPEN b", "TRANSFER a b 0"])
    assert r == ["OK", "OK", "ERR amount", "TOTAL 0"]
    # TRANSFER insufficient
    r = process_commands(["OPEN a", "OPEN b", "DEPOSIT a 3", "TRANSFER a b 4"])
    assert r == ["OK", "OK", "OK", "ERR insufficient", "TOTAL 3"]
    # TRANSFER ok
    r = process_commands(["OPEN a", "OPEN b", "DEPOSIT a 10", "TRANSFER a b 4", "BALANCE a", "BALANCE b"])
    assert r == ["OK", "OK", "OK", "OK", "6", "4", "TOTAL 10"]
    # BALANCE unknown
    r = process_commands(["BALANCE x"])
    assert r == ["ERR unknown", "TOTAL 0"]
    # Blank lines ignored
    r = process_commands(["", "  ", "OPEN a", ""])
    assert r == ["OK", "TOTAL 0"]
    # Failed command changes nothing (insufficient withdraw)
    r = process_commands(["OPEN a", "DEPOSIT a 5", "WITHDRAW a 100", "BALANCE a"])
    assert r == ["OK", "OK", "ERR insufficient", "5", "TOTAL 5"]
    # Example from task
    r = process_commands([
        "OPEN a", "OPEN b", "DEPOSIT a 100", "TRANSFER a b 30",
        "BALANCE b", "WITHDRAW b 50",
    ])
    assert r == ["OK", "OK", "OK", "OK", "30", "ERR insufficient", "TOTAL 100"]


if __name__ == "__main__":
    lines = sys.stdin.read().splitlines()
    sys.stdout.write("\n".join(process_commands(lines)) + "\n")
