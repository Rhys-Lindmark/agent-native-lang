import sys

accounts = {}

def open_account(name):
    if name in accounts:
        return "ERR exists"
    accounts[name] = 0
    return "OK"

def deposit(name, amt_str):
    if name not in accounts:
        return "ERR unknown"
    try:
        amt = int(amt_str)
    except ValueError:
        return "ERR amount"
    if amt <= 0:
        return "ERR amount"
    accounts[name] += amt
    return "OK"

def withdraw(name, amt_str):
    if name not in accounts:
        return "ERR unknown"
    try:
        amt = int(amt_str)
    except ValueError:
        return "ERR amount"
    if amt <= 0:
        return "ERR amount"
    if amt > accounts[name]:
        return "ERR insufficient"
    accounts[name] -= amt
    return "OK"

def transfer(frm, to, amt_str):
    if frm not in accounts or to not in accounts:
        return "ERR unknown"
    if frm == to:
        return "ERR self"
    try:
        amt = int(amt_str)
    except ValueError:
        return "ERR amount"
    if amt <= 0:
        return "ERR amount"
    if amt > accounts[frm]:
        return "ERR insufficient"
    accounts[frm] -= amt
    accounts[to] += amt
    return "OK"

def balance(name):
    if name not in accounts:
        return "ERR unknown"
    return str(accounts[name])

def total():
    return "TOTAL " + str(sum(accounts.values()))

def process_line(line):
    parts = line.split()
    if not parts:
        return None
    cmd = parts[0]
    if cmd == "OPEN":
        if len(parts) != 2:
            return "ERR amount"
        return open_account(parts[1])
    elif cmd == "DEPOSIT":
        if len(parts) != 3:
            return "ERR amount"
        return deposit(parts[1], parts[2])
    elif cmd == "WITHDRAW":
        if len(parts) != 3:
            return "ERR amount"
        return withdraw(parts[1], parts[2])
    elif cmd == "TRANSFER":
        if len(parts) != 4:
            return "ERR amount"
        return transfer(parts[1], parts[2], parts[3])
    elif cmd == "BALANCE":
        if len(parts) != 2:
            return "ERR unknown"
        return balance(parts[1])
    else:
        return "ERR unknown"

def selftest():
    global accounts
    # Test open
    accounts = {}
    assert open_account("a") == "OK"
    assert open_account("a") == "ERR exists"
    # Test deposit
    assert deposit("a", "100") == "OK"
    assert accounts["a"] == 100
    assert deposit("x", "10") == "ERR unknown"
    assert deposit("a", "0") == "ERR amount"
    assert deposit("a", "-5") == "ERR amount"
    assert deposit("a", "abc") == "ERR amount"
    # Test withdraw
    assert withdraw("a", "30") == "OK"
    assert accounts["a"] == 70
    assert withdraw("a", "100") == "ERR insufficient"
    assert accounts["a"] == 70
    assert withdraw("x", "10") == "ERR unknown"
    assert withdraw("a", "0") == "ERR amount"
    # Test transfer
    accounts = {}
    open_account("a")
    open_account("b")
    deposit("a", "100")
    assert transfer("a", "b", "30") == "OK"
    assert accounts["a"] == 70
    assert accounts["b"] == 30
    assert transfer("a", "a", "10") == "ERR self"
    assert transfer("a", "x", "10") == "ERR unknown"
    assert transfer("x", "a", "10") == "ERR unknown"
    assert transfer("a", "b", "1000") == "ERR insufficient"
    assert accounts["a"] == 70
    assert accounts["b"] == 30
    assert transfer("a", "b", "0") == "ERR amount"
    # Test balance
    assert balance("a") == "70"
    assert balance("x") == "ERR unknown"
    # Test total
    assert total() == "TOTAL 100"
    # Test process_line
    accounts = {}
    assert process_line("OPEN a") == "OK"
    assert process_line("DEPOSIT a 100") == "OK"
    assert process_line("BALANCE a") == "100"
    assert process_line("TRANSFER a b 10") == "ERR unknown"
    assert process_line("OPEN b") == "OK"
    assert process_line("TRANSFER a b 10") == "OK"
    assert process_line("BALANCE b") == "10"
    assert process_line("WITHDRAW b 50") == "ERR insufficient"
    accounts = {}

def main():
    global accounts
    accounts = {}
    out = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        res = process_line(line)
        if res is not None:
            out.append(res)
    out.append(total())
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
