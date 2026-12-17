import sys


class Bank:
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

        if cmd == "BALANCE":
            name = parts[1]
            if name not in self.accounts:
                return "ERR unknown"
            return str(self.accounts[name])

        if cmd in ("DEPOSIT", "WITHDRAW"):
            name = parts[1]
            amt_tok = parts[2]
            if name not in self.accounts:
                return "ERR unknown"
            amt = self._parse_amount(amt_tok)
            if amt is None:
                return "ERR amount"
            if cmd == "DEPOSIT":
                self.accounts[name] += amt
                return "OK"
            else:
                if amt > self.accounts[name]:
                    return "ERR insufficient"
                self.accounts[name] -= amt
                return "OK"

        if cmd == "TRANSFER":
            src, dst, amt_tok = parts[1], parts[2], parts[3]
            if src not in self.accounts or dst not in self.accounts:
                return "ERR unknown"
            if src == dst:
                return "ERR self"
            amt = self._parse_amount(amt_tok)
            if amt is None:
                return "ERR amount"
            if amt > self.accounts[src]:
                return "ERR insufficient"
            self.accounts[src] -= amt
            self.accounts[dst] += amt
            return "OK"

        return "ERR unknown"

    @staticmethod
    def _parse_amount(tok):
        try:
            v = int(tok)
        except ValueError:
            return None
        if v <= 0:
            return None
        return v

    def total(self):
        return sum(self.accounts.values())


def run(lines):
    bank = Bank()
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        res = bank.process(line)
        if res is not None:
            out.append(res)
    out.append(f"TOTAL {bank.total()}")
    return out


def selftest():
    # Rule: OPEN new account -> OK; duplicate -> ERR exists
    b = Bank()
    assert b.process("OPEN a") == "OK"
    assert b.process("OPEN a") == "ERR exists"

    # Rule: unknown account errors for BALANCE, DEPOSIT, WITHDRAW
    assert b.process("BALANCE z") == "ERR unknown"
    assert b.process("DEPOSIT z 10") == "ERR unknown"
    assert b.process("WITHDRAW z 10") == "ERR unknown"

    # Rule: TRANSFER unknown if either account missing
    assert b.process("TRANSFER a z 1") == "ERR unknown"
    assert b.process("TRANSFER z a 1") == "ERR unknown"

    # Rule: self transfer
    assert b.process("TRANSFER a a 1") == "ERR self"

    # Rule: amount must be positive integer
    assert b.process("DEPOSIT a 0") == "ERR amount"
    assert b.process("DEPOSIT a -5") == "ERR amount"
    assert b.process("WITHDRAW a 0") == "ERR amount"
    assert b.process("WITHDRAW a -3") == "ERR amount"
    assert b.process("TRANSFER a a 0") == "ERR self"  # self checked before amount
    assert b.process("DEPOSIT a abc") == "ERR amount"

    # Rule: insufficient funds; failed command changes nothing
    b2 = Bank()
    b2.process("OPEN x")
    b2.process("OPEN y")
    b2.process("DEPOSIT x 50")
    assert b2.process("WITHDRAW x 51") == "ERR insufficient"
    assert b2.accounts["x"] == 50
    assert b2.process("TRANSFER x y 51") == "ERR insufficient"
    assert b2.accounts["x"] == 50 and b2.accounts["y"] == 0

    # Rule: successful operations
    assert b2.process("WITHDRAW x 20") == "OK"
    assert b2.accounts["x"] == 30
    assert b2.process("TRANSFER x y 10") == "OK"
    assert b2.accounts["x"] == 20 and b2.accounts["y"] == 10
    assert b2.process("BALANCE x") == "20"

    # Rule: order of error checks
    # exists before anything else in OPEN
    b3 = Bank()
    b3.process("OPEN p")
    assert b3.process("OPEN p") == "ERR exists"
    # unknown before self in TRANSFER
    assert b3.process("TRANSFER q q 5") == "ERR unknown"
    # self before amount
    assert b3.process("TRANSFER p p -1") == "ERR self"
    # amount before insufficient
    b3.process("DEPOSIT p 5")
    assert b3.process("WITHDRAW p -100") == "ERR amount"
    assert b3.process("TRANSFER p p -100") == "ERR self"

    # Rule: balances never negative
    b4 = Bank()
    b4.process("OPEN m")
    b4.process("DEPOSIT m 10")
    b4.process("WITHDRAW m 10")
    assert b4.accounts["m"] == 0
    assert b4.process("WITHDRAW m 1") == "ERR insufficient"

    # Rule: total is sum of balances
    b5 = Bank()
    b5.process("OPEN i")
    b5.process("OPEN j")
    b5.process("DEPOSIT i 7")
    b5.process("DEPOSIT j 3")
    assert b5.total() == 10

    # Rule: example flow
    example = [
        "OPEN a", "OPEN b", "DEPOSIT a 100", "TRANSFER a b 30",
        "BALANCE b", "WITHDRAW b 50",
    ]
    assert run(example) == [
        "OK", "OK", "OK", "OK", "30", "ERR insufficient", "TOTAL 100"
    ]

    # Rule: blank lines ignored
    assert run(["", "OPEN a", "", "BALANCE a", ""]) == ["OK", "0", "TOTAL 0"]


if __name__ == "__main__":
    lines = sys.stdin.read().splitlines()
    for line in run(lines):
        print(line)
