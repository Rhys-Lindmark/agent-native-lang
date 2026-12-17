import sys

def process_command(accounts, line):
    parts = line.split()
    if not parts:
        return None
    cmd = parts[0]

    if cmd == "OPEN":
        name = parts[1]
        if name in accounts:
            return "ERR exists"
        accounts[name] = 0
        return "OK"

    if cmd == "DEPOSIT":
        name = parts[1]
        amt_s = parts[2]
        if name not in accounts:
            return "ERR unknown"
        if not is_positive_int(amt_s):
            return "ERR amount"
        accounts[name] += int(amt_s)
        return "OK"

    if cmd == "WITHDRAW":
        name = parts[1]
        amt_s = parts[2]
        if name not in accounts:
            return "ERR unknown"
        if not is_positive_int(amt_s):
            return "ERR amount"
        amt = int(amt_s)
        if amt > accounts[name]:
            return "ERR insufficient"
        accounts[name] -= amt
        return "OK"

    if cmd == "TRANSFER":
        src = parts[1]
        dst = parts[2]
        amt_s = parts[3]
        if src not in accounts or dst not in accounts:
            return "ERR unknown"
        if src == dst:
            return "ERR self"
        if not is_positive_int(amt_s):
            return "ERR amount"
        amt = int(amt_s)
        if amt > accounts[src]:
            return "ERR insufficient"
        accounts[src] -= amt
        accounts[dst] += amt
        return "OK"

    if cmd == "BALANCE":
        name = parts[1]
        if name not in accounts:
            return "ERR unknown"
        return str(accounts[name])

    return "ERR unknown"


def is_positive_int(s):
    # integer token, positive
    try:
        v = int(s)
    except ValueError:
        return False
    return v > 0


def run(lines):
    accounts = {}
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        res = process_command(accounts, line)
        if res is not None:
            out.append(res)
    total = sum(accounts.values())
    out.append(f"TOTAL {total}")
    return out


def selftest():
    # OPEN of existing account
    a = {}
    assert process_command(a, "OPEN x") == "OK"
    assert process_command(a, "OPEN x") == "ERR exists"
    assert a["x"] == 0

    # unknown account
    assert process_command(a, "DEPOSIT y 10") == "ERR unknown"
    assert process_command(a, "WITHDRAW y 10") == "ERR unknown"
    assert process_command(a, "BALANCE y") == "ERR unknown"
    assert process_command(a, "TRANSFER y x 10") == "ERR unknown"
    assert process_command(a, "TRANSFER x y 10") == "ERR unknown"

    # self transfer
    assert process_command(a, "OPEN z") == "OK"
    assert process_command(a, "TRANSFER x x 5") == "ERR self"

    # amount errors
    assert process_command(a, "DEPOSIT x 0") == "ERR amount"
    assert process_command(a, "DEPOSIT x -5") == "ERR amount"
    assert process_command(a, "WITHDRAW x 0") == "ERR amount"
    assert process_command(a, "WITHDRAW x -1") == "ERR amount"
    assert process_command(a, "TRANSFER x z 0") == "ERR amount"
    assert process_command(a, "TRANSFER x z -3") == "ERR amount"
    assert process_command(a, "DEPOSIT x abc") == "ERR amount"

    # insufficient
    assert process_command(a, "DEPOSIT x 10") == "OK"
    assert process_command(a, "WITHDRAW x 11") == "ERR insufficient"
    assert process_command(a, "TRANSFER x z 11") == "ERR insufficient"
    assert a["x"] == 10
    assert a["z"] == 0

    # success cases
    assert process_command(a, "WITHDRAW x 4") == "OK"
    assert a["x"] == 6
    assert process_command(a, "TRANSFER x z 6") == "OK"
    assert a["x"] == 0
    assert a["z"] == 6
    assert process_command(a, "BALANCE z") == "6"

    # failed command changes nothing
    before = dict(a)
    process_command(a, "TRANSFER x z 100")
    assert a == before

    # full run / total
    lines = [
        "OPEN a",
        "OPEN b",
        "DEPOSIT a 100",
        "TRANSFER a b 30",
        "BALANCE b",
        "WITHDRAW b 50",
    ]
    assert run(lines) == ["OK", "OK", "OK", "OK", "30", "ERR insufficient", "TOTAL 100"]

    # blank lines ignored
    assert run(["", "OPEN a", "  ", "BALANCE a"]) == ["OK", "0", "TOTAL 0"]


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read().splitlines()
    for line in run(data):
        print(line)
