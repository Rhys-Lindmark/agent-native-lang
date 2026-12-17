import sys


def process(commands):
    accounts = {}
    out = []

    def parse_amt(tok):
        try:
            v = int(tok)
        except ValueError:
            return None
        return v

    for line in commands:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]

        if cmd == "OPEN":
            if len(parts) < 2:
                out.append("ERR unknown")
                continue
            name = parts[1]
            if name in accounts:
                out.append("ERR exists")
            else:
                accounts[name] = 0
                out.append("OK")

        elif cmd == "DEPOSIT":
            if len(parts) < 3:
                out.append("ERR unknown")
                continue
            name = parts[1]
            amt = parse_amt(parts[2])
            if name not in accounts:
                out.append("ERR unknown")
            elif amt is None or amt <= 0:
                out.append("ERR amount")
            else:
                accounts[name] += amt
                out.append("OK")

        elif cmd == "WITHDRAW":
            if len(parts) < 3:
                out.append("ERR unknown")
                continue
            name = parts[1]
            amt = parse_amt(parts[2])
            if name not in accounts:
                out.append("ERR unknown")
            elif amt is None or amt <= 0:
                out.append("ERR amount")
            elif amt > accounts[name]:
                out.append("ERR insufficient")
            else:
                accounts[name] -= amt
                out.append("OK")

        elif cmd == "TRANSFER":
            if len(parts) < 4:
                out.append("ERR unknown")
                continue
            src = parts[1]
            dst = parts[2]
            amt = parse_amt(parts[3])
            if src not in accounts or dst not in accounts:
                out.append("ERR unknown")
            elif src == dst:
                out.append("ERR self")
            elif amt is None or amt <= 0:
                out.append("ERR amount")
            elif amt > accounts[src]:
                out.append("ERR insufficient")
            else:
                accounts[src] -= amt
                accounts[dst] += amt
                out.append("OK")

        elif cmd == "BALANCE":
            if len(parts) < 2:
                out.append("ERR unknown")
                continue
            name = parts[1]
            if name not in accounts:
                out.append("ERR unknown")
            else:
                out.append(str(accounts[name]))

        else:
            out.append("ERR unknown")

    out.append("TOTAL " + str(sum(accounts.values())))
    return out


def run(commands):
    return "\n".join(process(commands))


def selftest():
    # OPEN existing
    assert process(["OPEN a", "OPEN a"]) == ["OK", "ERR exists", "TOTAL 0"]

    # unknown for DEPOSIT
    assert process(["DEPOSIT x 5"]) == ["ERR unknown", "TOTAL 0"]

    # unknown for WITHDRAW
    assert process(["WITHDRAW x 5"]) == ["ERR unknown", "TOTAL 0"]

    # unknown for BALANCE
    assert process(["BALANCE x"]) == ["ERR unknown", "TOTAL 0"]

    # unknown for TRANSFER (source)
    assert process(["OPEN a", "TRANSFER x a 1"]) == ["OK", "ERR unknown", "TOTAL 0"]

    # unknown for TRANSFER (dest)
    assert process(["OPEN a", "TRANSFER a x 1"]) == ["OK", "ERR unknown", "TOTAL 0"]

    # self transfer
    assert process(["OPEN a", "DEPOSIT a 10", "TRANSFER a a 5"]) == [
        "OK", "OK", "ERR self", "TOTAL 10"
    ]

    # amount zero
    assert process(["OPEN a", "DEPOSIT a 0"]) == ["OK", "ERR amount", "TOTAL 0"]

    # amount negative
    assert process(["OPEN a", "DEPOSIT a -5"]) == ["OK", "ERR amount", "TOTAL 0"]

    # amount non-integer
    assert process(["OPEN a", "DEPOSIT a abc"]) == ["OK", "ERR amount", "TOTAL 0"]

    # withdraw amount invalid
    assert process(["OPEN a", "WITHDRAW a 0"]) == ["OK", "ERR amount", "TOTAL 0"]

    # transfer amount invalid
    assert process(["OPEN a", "OPEN b", "TRANSFER a b 0"]) == [
        "OK", "OK", "ERR amount", "TOTAL 0"
    ]

    # insufficient withdraw
    assert process(["OPEN a", "DEPOSIT a 10", "WITHDRAW a 11"]) == [
        "OK", "OK", "ERR insufficient", "TOTAL 10"
    ]

    # insufficient transfer
    assert process(["OPEN a", "OPEN b", "DEPOSIT a 5", "TRANSFER a b 6"]) == [
        "OK", "OK", "OK", "ERR insufficient", "TOTAL 5"
    ]

    # successful transfer
    assert process(["OPEN a", "OPEN b", "DEPOSIT a 100", "TRANSFER a b 30", "BALANCE b"]) == [
        "OK", "OK", "OK", "OK", "30", "TOTAL 100"
    ]

    # failed command changes nothing
    assert process(["OPEN a", "DEPOSIT a 10", "WITHDRAW a 100", "BALANCE a"]) == [
        "OK", "OK", "ERR insufficient", "10", "TOTAL 10"
    ]

    # blank lines ignored
    assert process(["", "OPEN a", "  ", "BALANCE a"]) == ["OK", "0", "TOTAL 0"]

    # exact balance withdraw ok
    assert process(["OPEN a", "DEPOSIT a 10", "WITHDRAW a 10", "BALANCE a"]) == [
        "OK", "OK", "OK", "0", "TOTAL 0"
    ]

    # exact balance transfer ok
    assert process(["OPEN a", "OPEN b", "DEPOSIT a 10", "TRANSFER a b 10", "BALANCE a", "BALANCE b"]) == [
        "OK", "OK", "OK", "OK", "0", "10", "TOTAL 10"
    ]

    # multiple accounts total
    assert process(["OPEN a", "OPEN b", "DEPOSIT a 5", "DEPOSIT b 7"]) == [
        "OK", "OK", "OK", "OK", "TOTAL 12"
    ]


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read().splitlines()
    result = process(data)
    sys.stdout.write("\n".join(result) + "\n")
