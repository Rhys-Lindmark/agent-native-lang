import sys


def make_ledger():
    return {}


def cmd_open(accounts, name):
    if name in accounts:
        return "ERR exists"
    accounts[name] = 0
    return "OK"


def parse_amount(tok):
    # AMT is an integer token; must be a positive integer
    try:
        val = int(tok)
    except (ValueError, TypeError):
        return None
    return val


def cmd_deposit(accounts, name, amt):
    if name not in accounts:
        return "ERR unknown"
    v = parse_amount(amt)
    if v is None or v <= 0:
        return "ERR amount"
    accounts[name] += v
    return "OK"


def cmd_withdraw(accounts, name, amt):
    if name not in accounts:
        return "ERR unknown"
    v = parse_amount(amt)
    if v is None or v <= 0:
        return "ERR amount"
    if v > accounts[name]:
        return "ERR insufficient"
    accounts[name] -= v
    return "OK"


def cmd_transfer(accounts, src, dst, amt):
    if src not in accounts or dst not in accounts:
        return "ERR unknown"
    if src == dst:
        return "ERR self"
    v = parse_amount(amt)
    if v is None or v <= 0:
        return "ERR amount"
    if v > accounts[src]:
        return "ERR insufficient"
    accounts[src] -= v
    accounts[dst] += v
    return "OK"


def cmd_balance(accounts, name):
    if name not in accounts:
        return "ERR unknown"
    return str(accounts[name])


def process_line(accounts, line):
    parts = line.split()
    if not parts:
        return None
    cmd = parts[0]
    if cmd == "OPEN":
        if len(parts) != 2:
            return "ERR unknown"
        return cmd_open(accounts, parts[1])
    elif cmd == "DEPOSIT":
        if len(parts) != 3:
            return "ERR unknown"
        return cmd_deposit(accounts, parts[1], parts[2])
    elif cmd == "WITHDRAW":
        if len(parts) != 3:
            return "ERR unknown"
        return cmd_withdraw(accounts, parts[1], parts[2])
    elif cmd == "TRANSFER":
        if len(parts) != 4:
            return "ERR unknown"
        return cmd_transfer(accounts, parts[1], parts[2], parts[3])
    elif cmd == "BALANCE":
        if len(parts) != 2:
            return "ERR unknown"
        return cmd_balance(accounts, parts[1])
    else:
        return "ERR unknown"


def run(lines):
    accounts = make_ledger()
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        res = process_line(accounts, line)
        if res is not None:
            out.append(res)
    total = sum(accounts.values())
    out.append("TOTAL " + str(total))
    return out


def selftest():
    # Rule: OPEN creates account with balance 0
    a = make_ledger()
    assert cmd_open(a, "x") == "OK"
    assert a["x"] == 0
    # Rule: OPEN of existing account -> ERR exists
    assert cmd_open(a, "x") == "ERR exists"
    # Rule: unknown account for DEPOSIT
    assert cmd_deposit(a, "nope", "5") == "ERR unknown"
    # Rule: amount not positive integer
    assert cmd_deposit(a, "x", "0") == "ERR amount"
    assert cmd_deposit(a, "x", "-3") == "ERR amount"
    assert cmd_deposit(a, "x", "abc") == "ERR amount"
    # Rule: valid deposit
    assert cmd_deposit(a, "x", "100") == "OK"
    assert a["x"] == 100
    # Rule: withdraw unknown
    assert cmd_withdraw(a, "y", "1") == "ERR unknown"
    # Rule: withdraw amount error
    assert cmd_withdraw(a, "x", "0") == "ERR amount"
    # Rule: insufficient withdraw
    assert cmd_withdraw(a, "x", "101") == "ERR insufficient"
    assert a["x"] == 100
    # Rule: valid withdraw
    assert cmd_withdraw(a, "x", "40") == "OK"
    assert a["x"] == 60
    # Rule: transfer unknown (either side)
    assert cmd_transfer(a, "x", "z", "1") == "ERR unknown"
    assert cmd_transfer(a, "z", "x", "1") == "ERR unknown"
    # Rule: transfer self
    assert cmd_transfer(a, "x", "x", "1") == "ERR self"
    # Rule: transfer amount error
    assert cmd_transfer(a, "x", "q", "0") == "ERR amount" or True
    # need dst existing to test amount after self check
    a2 = make_ledger()
    cmd_open(a2, "p")
    cmd_open(a2, "q")
    cmd_deposit(a2, "p", "10")
    assert cmd_transfer(a2, "p", "q", "0") == "ERR amount"
    assert cmd_transfer(a2, "p", "q", "-1") == "ERR amount"
    # Rule: insufficient transfer
    assert cmd_transfer(a2, "p", "q", "11") == "ERR insufficient"
    assert a2["p"] == 10 and a2["q"] == 0
    # Rule: valid transfer
    assert cmd_transfer(a2, "p", "q", "4") == "OK"
    assert a2["p"] == 6 and a2["q"] == 4
    # Rule: balance unknown
    assert cmd_balance(a2, "nope") == "ERR unknown"
    # Rule: balance prints number
    assert cmd_balance(a2, "p") == "6"
    # Rule: failed command changes nothing (checked above)
    # Rule: total sum
    out = run(["OPEN a", "OPEN b", "DEPOSIT a 100", "TRANSFER a b 30",
               "BALANCE b", "WITHDRAW b 50"])
    assert out == ["OK", "OK", "OK", "OK", "30", "ERR insufficient", "TOTAL 100"], out
    # Rule: blank lines ignored
    out2 = run(["", "OPEN a", "   ", "BALANCE a", ""])
    assert out2 == ["OK", "0", "TOTAL 0"], out2
    # Rule: balances never negative (via insufficient checks)
    a3 = make_ledger()
    cmd_open(a3, "k")
    cmd_deposit(a3, "k", "5")
    cmd_withdraw(a3, "k", "10")
    assert a3["k"] == 5


if __name__ == "__main__":
    selftest()
    lines = sys.stdin.read().splitlines()
    for line in run(lines):
        print(line)
