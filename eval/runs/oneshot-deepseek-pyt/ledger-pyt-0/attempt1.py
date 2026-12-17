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
        amt = parts[2]
        if name not in accounts:
            return "ERR unknown"
        try:
            amount = int(amt)
        except ValueError:
            return "ERR amount"
        if amount <= 0:
            return "ERR amount"
        accounts[name] += amount
        return "OK"

    if cmd == "WITHDRAW":
        name = parts[1]
        amt = parts[2]
        if name not in accounts:
            return "ERR unknown"
        try:
            amount = int(amt)
        except ValueError:
            return "ERR amount"
        if amount <= 0:
            return "ERR amount"
        if amount > accounts[name]:
            return "ERR insufficient"
        accounts[name] -= amount
        return "OK"

    if cmd == "TRANSFER":
        src = parts[1]
        dst = parts[2]
        amt = parts[3]
        if src not in accounts or dst not in accounts:
            return "ERR unknown"
        if src == dst:
            return "ERR self"
        try:
            amount = int(amt)
        except ValueError:
            return "ERR amount"
        if amount <= 0:
            return "ERR amount"
        if amount > accounts[src]:
            return "ERR insufficient"
        accounts[src] -= amount
        accounts[dst] += amount
        return "OK"

    if cmd == "BALANCE":
        name = parts[1]
        if name not in accounts:
            return "ERR unknown"
        return str(accounts[name])

    return "ERR unknown"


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
    out.append("TOTAL " + str(sum(accounts.values())))
    return "\n".join(out)


def selftest():
    # OPEN new account
    a = {}
    assert process_command(a, "OPEN x") == "OK"
    assert a["x"] == 0

    # OPEN existing account
    assert process_command(a, "OPEN x") == "ERR exists"

    # DEPOSIT unknown
    assert process_command(a, "DEPOSIT y 10") == "ERR unknown"

    # DEPOSIT positive
    assert process_command(a, "DEPOSIT x 50") == "OK"
    assert a["x"] == 50

    # DEPOSIT zero / negative
    assert process_command(a, "DEPOSIT x 0") == "ERR amount"
    assert process_command(a, "DEPOSIT x -5") == "ERR amount"
    assert a["x"] == 50

    # DEPOSIT non-integer
    assert process_command(a, "DEPOSIT x abc") == "ERR amount"

    # WITHDRAW unknown
    assert process_command(a, "WITHDRAW y 10") == "ERR unknown"

    # WITHDRAW insufficient
    assert process_command(a, "WITHDRAW x 100") == "ERR insufficient"
    assert a["x"] == 50

    # WITHDRAW positive
    assert process_command(a, "WITHDRAW x 20") == "OK"
    assert a["x"] == 30

    # WITHDRAW zero / negative
    assert process_command(a, "WITHDRAW x 0") == "ERR amount"
    assert process_command(a, "WITHDRAW x -1") == "ERR amount"

    # BALANCE
    assert process_command(a, "BALANCE x") == "30"

    # BALANCE unknown
    assert process_command(a, "BALANCE z") == "ERR unknown"

    # TRANSFER unknown source
    b = {"m": 10, "n": 5}
    assert process_command(b, "TRANSFER q n 1") == "ERR unknown"
    assert process_command(b, "TRANSFER m q 1") == "ERR unknown"

    # TRANSFER self
    assert process_command(b, "TRANSFER m m 1") == "ERR self"

    # TRANSFER amount errors
    assert process_command(b, "TRANSFER m n 0") == "ERR amount"
    assert process_command(b, "TRANSFER m n -3") == "ERR amount"
    assert process_command(b, "TRANSFER m n xyz") == "ERR amount"

    # TRANSFER insufficient
    assert process_command(b, "TRANSFER m n 100") == "ERR insufficient"
    assert b["m"] == 10 and b["n"] == 5

    # TRANSFER success
    assert process_command(b, "TRANSFER m n 4") == "OK"
    assert b["m"] == 6 and b["n"] == 9

    # Failed command changes nothing (insufficient then check)
    assert process_command(b, "WITHDRAW n 100") == "ERR insufficient"
    assert b["n"] == 9

    # End-to-end example
    example = [
        "OPEN a",
        "OPEN b",
        "DEPOSIT a 100",
        "TRANSFER a b 30",
        "BALANCE b",
        "WITHDRAW b 50",
    ]
    expected = "OK\nOK\nOK\nOK\n30\nERR insufficient\nTOTAL 100"
    assert run(example) == expected

    # Blank lines ignored
    assert run(["OPEN a", "", "  ", "BALANCE a"]) == "OK\n0\nTOTAL 0"

    # Total sums balances
    assert run(["OPEN a", "OPEN b", "DEPOSIT a 5", "DEPOSIT b 7"]) == "OK\nOK\nOK\nOK\nTOTAL 12"

    # Balances never negative via failed withdraw
    assert run(["OPEN a", "DEPOSIT a 10", "WITHDRAW a 20"]) == "OK\nOK\nERR insufficient\nTOTAL 10"


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read().splitlines()
    result = run(data)
    if result:
        sys.stdout.write(result + "\n")
