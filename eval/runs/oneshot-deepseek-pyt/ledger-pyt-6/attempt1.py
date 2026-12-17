import sys


class Ledger:
    def __init__(self):
        self.accounts = {}

    def open(self, name):
        if name in self.accounts:
            return "ERR exists"
        self.accounts[name] = 0
        return "OK"

    def deposit(self, name, amt):
        if name not in self.accounts:
            return "ERR unknown"
        if amt <= 0:
            return "ERR amount"
        self.accounts[name] += amt
        return "OK"

    def withdraw(self, name, amt):
        if name not in self.accounts:
            return "ERR unknown"
        if amt <= 0:
            return "ERR amount"
        if amt > self.accounts[name]:
            return "ERR insufficient"
        self.accounts[name] -= amt
        return "OK"

    def transfer(self, src, dst, amt):
        if src not in self.accounts or dst not in self.accounts:
            return "ERR unknown"
        if src == dst:
            return "ERR self"
        if amt <= 0:
            return "ERR amount"
        if amt > self.accounts[src]:
            return "ERR insufficient"
        self.accounts[src] -= amt
        self.accounts[dst] += amt
        return "OK"

    def balance(self, name):
        if name not in self.accounts:
            return "ERR unknown"
        return str(self.accounts[name])

    def total(self):
        return sum(self.accounts.values())


def parse_amount(token):
    """Return int if token is a valid integer, else None."""
    try:
        return int(token)
    except ValueError:
        return None


def process_command(ledger, parts):
    cmd = parts[0]
    if cmd == "OPEN":
        return ledger.open(parts[1])
    elif cmd == "DEPOSIT":
        amt = parse_amount(parts[2])
        if amt is None:
            # Treat non-integer as amount error after existence check
            if parts[1] not in ledger.accounts:
                return "ERR unknown"
            return "ERR amount"
        return ledger.deposit(parts[1], amt)
    elif cmd == "WITHDRAW":
        amt = parse_amount(parts[2])
        if amt is None:
            if parts[1] not in ledger.accounts:
                return "ERR unknown"
            return "ERR amount"
        return ledger.withdraw(parts[1], amt)
    elif cmd == "TRANSFER":
        amt = parse_amount(parts[3])
        if amt is None:
            if parts[1] not in ledger.accounts or parts[2] not in ledger.accounts:
                return "ERR unknown"
            if parts[1] == parts[2]:
                return "ERR self"
            return "ERR amount"
        return ledger.transfer(parts[1], parts[2], amt)
    elif cmd == "BALANCE":
        return ledger.balance(parts[1])
    return "ERR unknown"


def run(lines):
    ledger = Ledger()
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        out.append(process_command(ledger, parts))
    out.append("TOTAL " + str(ledger.total()))
    return "\n".join(out)


def selftest():
    # OPEN existing
    L = Ledger()
    assert L.open("a") == "OK"
    assert L.open("a") == "ERR exists"

    # unknown
    L = Ledger()
    assert L.deposit("x", 10) == "ERR unknown"
    assert L.withdraw("x", 10) == "ERR unknown"
    assert L.balance("x") == "ERR unknown"
    assert L.transfer("x", "y", 10) == "ERR unknown"
    L.open("a")
    assert L.transfer("a", "y", 10) == "ERR unknown"
    assert L.transfer("x", "a", 10) == "ERR unknown"

    # self
    L = Ledger()
    L.open("a")
    L.open("b")
    L.deposit("a", 100)
    assert L.transfer("a", "a", 10) == "ERR self"

    # amount
    L = Ledger()
    L.open("a")
    assert L.deposit("a", 0) == "ERR amount"
    assert L.deposit("a", -5) == "ERR amount"
    L.deposit("a", 100)
    assert L.withdraw("a", 0) == "ERR amount"
    assert L.withdraw("a", -1) == "ERR amount"
    L.open("b")
    assert L.transfer("a", "b", 0) == "ERR amount"
    assert L.transfer("a", "b", -3) == "ERR amount"

    # insufficient
    L = Ledger()
    L.open("a")
    L.open("b")
    L.deposit("a", 50)
    assert L.withdraw("a", 51) == "ERR insufficient"
    assert L.withdraw("a", 50) == "OK"
    assert L.accounts["a"] == 0
    L.deposit("a", 30)
    assert L.transfer("a", "b", 31) == "ERR insufficient"
    assert L.transfer("a", "b", 30) == "OK"
    assert L.accounts["a"] == 0
    assert L.accounts["b"] == 30

    # failed command changes nothing
    L = Ledger()
    L.open("a")
    L.open("b")
    L.deposit("a", 10)
    L.transfer("a", "b", 100)
    assert L.accounts["a"] == 10
    assert L.accounts["b"] == 0

    # balances never negative
    L = Ledger()
    L.open("a")
    L.withdraw("a", 1)
    assert L.accounts["a"] == 0

    # total
    L = Ledger()
    L.open("a")
    L.open("b")
    L.deposit("a", 100)
    L.transfer("a", "b", 30)
    assert L.total() == 100

    # full run matches example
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

    # blank lines ignored
    assert run(["", "OPEN a", "", "BALANCE a", ""]) == "OK\n0\nTOTAL 0"

    # error ordering: unknown before amount
    L = Ledger()
    assert L.deposit("x", 0) == "ERR unknown"
    assert L.withdraw("x", -5) == "ERR unknown"
    L.open("a")
    L.open("b")
    assert L.transfer("a", "b", 0) == "ERR amount"
    assert L.transfer("a", "a", 0) == "ERR self"

    # non-integer amount
    assert run(["OPEN a", "DEPOSIT a xyz"]) == "OK\nERR amount\nTOTAL 0"
    assert run(["OPEN a", "DEPOSIT a abc"]) == "OK\nERR amount\nTOTAL 0"


def main():
    data = sys.stdin.read().splitlines()
    sys.stdout.write(run(data))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
