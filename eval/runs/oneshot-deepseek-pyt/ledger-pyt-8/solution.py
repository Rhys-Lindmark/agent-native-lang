import sys


class Ledger:
    def __init__(self):
        self.accounts = {}

    def process(self, line):
        parts = line.split()
        if not parts:
            return None
        cmd = parts[0]
        if cmd == "OPEN":
            name = parts[1]
            if name in self.accounts:
                return "ERR exists"
            self.accounts[name] = 0
            return "OK"
        elif cmd == "DEPOSIT":
            name, amt_s = parts[1], parts[2]
            if name not in self.accounts:
                return "ERR unknown"
            amt = self._parse_amt(amt_s)
            if amt is None:
                return "ERR amount"
            self.accounts[name] += amt
            return "OK"
        elif cmd == "WITHDRAW":
            name, amt_s = parts[1], parts[2]
            if name not in self.accounts:
                return "ERR unknown"
            amt = self._parse_amt(amt_s)
            if amt is None:
                return "ERR amount"
            if amt > self.accounts[name]:
                return "ERR insufficient"
            self.accounts[name] -= amt
            return "OK"
        elif cmd == "TRANSFER":
            frm, to, amt_s = parts[1], parts[2], parts[3]
            if frm not in self.accounts or to not in self.accounts:
                return "ERR unknown"
            if frm == to:
                return "ERR self"
            amt = self._parse_amt(amt_s)
            if amt is None:
                return "ERR amount"
            if amt > self.accounts[frm]:
                return "ERR insufficient"
            self.accounts[frm] -= amt
            self.accounts[to] += amt
            return "OK"
        elif cmd == "BALANCE":
            name = parts[1]
            if name not in self.accounts:
                return "ERR unknown"
            return str(self.accounts[name])
        else:
            return "ERR unknown"

    @staticmethod
    def _parse_amt(s):
        try:
            v = int(s)
        except ValueError:
            return None
        if v <= 0:
            return None
        return v

    def total(self):
        return sum(self.accounts.values())


def run(lines):
    ledger = Ledger()
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        res = ledger.process(line)
        if res is not None:
            out.append(res)
    out.append(f"TOTAL {ledger.total()}")
    return out


def selftest():
    # Rule: OPEN creates account with balance 0
    l = Ledger()
    assert l.process("OPEN a") == "OK"
    assert l.accounts["a"] == 0

    # Rule: OPEN of existing account -> ERR exists
    assert l.process("OPEN a") == "ERR exists"

    # Rule: unknown account for DEPOSIT/WITHDRAW/BALANCE
    assert l.process("DEPOSIT zz 5") == "ERR unknown"
    assert l.process("WITHDRAW zz 5") == "ERR unknown"
    assert l.process("BALANCE zz") == "ERR unknown"

    # Rule: TRANSFER unknown (either side)
    l.process("OPEN b")
    assert l.process("TRANSFER a zz 1") == "ERR unknown"
    assert l.process("TRANSFER zz a 1") == "ERR unknown"

    # Rule: TRANSFER self -> ERR self
    assert l.process("TRANSFER a a 1") == "ERR self"

    # Rule: amount must be positive integer
    assert l.process("DEPOSIT a 0") == "ERR amount"
    assert l.process("DEPOSIT a -5") == "ERR amount"
    assert l.process("DEPOSIT a abc") == "ERR amount"
    assert l.process("WITHDRAW a 0") == "ERR amount"
    assert l.process("TRANSFER a b 0") == "ERR amount"
    assert l.process("TRANSFER a b -1") == "ERR amount"

    # Rule: insufficient funds for WITHDRAW/TRANSFER
    assert l.process("WITHDRAW a 10") == "ERR insufficient"
    assert l.process("TRANSFER a b 10") == "ERR insufficient"

    # Rule: failed command changes nothing
    assert l.accounts["a"] == 0
    assert l.accounts["b"] == 0

    # Rule: successful deposit/withdraw/transfer
    assert l.process("DEPOSIT a 100") == "OK"
    assert l.accounts["a"] == 100
    assert l.process("TRANSFER a b 30") == "OK"
    assert l.accounts["a"] == 70
    assert l.accounts["b"] == 30
    assert l.process("WITHDRAW b 10") == "OK"
    assert l.accounts["b"] == 20
    assert l.process("BALANCE b") == "20"

    # Rule: balances never negative
    assert l.process("WITHDRAW a 1000") == "ERR insufficient"
    assert l.accounts["a"] == 70

    # Rule: TOTAL is sum of balances
    assert l.total() == 90

    # Rule: blank lines ignored
    out = run(["", "OPEN x", "  ", "DEPOSIT x 5", "BALANCE x"])
    assert out == ["OK", "OK", "5", "TOTAL 5"]

    # Rule: example from task
    example = [
        "OPEN a",
        "OPEN b",
        "DEPOSIT a 100",
        "TRANSFER a b 30",
        "BALANCE b",
        "WITHDRAW b 50",
    ]
    expected = [
        "OK",
        "OK",
        "OK",
        "OK",
        "30",
        "ERR insufficient",
        "TOTAL 100",
    ]
    assert run(example) == expected


if __name__ == "__main__":
    selftest()
    lines = sys.stdin.read().splitlines()
    for line in run(lines):
        print(line)
