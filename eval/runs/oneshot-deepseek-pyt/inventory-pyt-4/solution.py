import sys


def is_valid_qty(s):
    if not isinstance(s, str) or not s:
        return False
    if not s.isdigit():
        return False
    if len(s) > 1 and s[0] == '0':
        return False
    return True


class Warehouse:
    def __init__(self):
        self.stock = {}       # sku -> total units in warehouse
        self.orders = {}      # order_id -> (sku, qty) for reserved orders
        self.used_orders = set()  # all order ids ever used
        self.reserved = {}    # sku -> units held by reserved orders

    def _available(self, sku):
        return self.stock.get(sku, 0) - self.reserved.get(sku, 0)

    def process(self, line):
        tokens = line.split()
        if not tokens:
            return None
        cmd = tokens[0]

        if cmd == "ADD":
            if len(tokens) != 3:
                return "ERR bad command"
            sku, q = tokens[1], tokens[2]
            if not is_valid_qty(q):
                return "ERR qty"
            q = int(q)
            self.stock[sku] = self.stock.get(sku, 0) + q
            return "OK"

        elif cmd == "RESERVE":
            if len(tokens) != 4:
                return "ERR bad command"
            order, sku, q = tokens[1], tokens[2], tokens[3]
            if order in self.used_orders:
                return "ERR order exists"
            if not is_valid_qty(q):
                return "ERR qty"
            if sku not in self.stock:
                return "ERR unknown sku"
            q = int(q)
            if q > self._available(sku):
                return "ERR insufficient"
            self.used_orders.add(order)
            self.orders[order] = (sku, q)
            self.reserved[sku] = self.reserved.get(sku, 0) + q
            return "OK"

        elif cmd == "SHIP":
            if len(tokens) != 2:
                return "ERR bad command"
            order = tokens[1]
            if order not in self.orders:
                if order in self.used_orders:
                    return "ERR not reserved"
                return "ERR unknown order"
            sku, q = self.orders.pop(order)
            self.reserved[sku] -= q
            self.stock[sku] -= q
            return "OK"

        elif cmd == "CANCEL":
            if len(tokens) != 2:
                return "ERR bad command"
            order = tokens[1]
            if order not in self.orders:
                if order in self.used_orders:
                    return "ERR not reserved"
                return "ERR unknown order"
            sku, q = self.orders.pop(order)
            self.reserved[sku] -= q
            return "OK"

        elif cmd == "STOCK":
            if len(tokens) != 2:
                return "ERR bad command"
            sku = tokens[1]
            if sku not in self.stock:
                return "ERR unknown sku"
            return f"{self._available(sku)} {self.reserved.get(sku, 0)}"

        else:
            return "ERR bad command"


def run(lines):
    w = Warehouse()
    out = []
    for line in lines:
        if not line.strip():
            continue
        res = w.process(line)
        if res is not None:
            out.append(res)
    return out


def selftest():
    # Rule: wrong number of tokens or unknown command -> ERR bad command
    assert run(["ADD a"]) == ["ERR bad command"]
    assert run(["ADD a 5 6"]) == ["ERR bad command"]
    assert run(["FOO"]) == ["ERR bad command"]
    assert run(["STOCK"]) == ["ERR bad command"]
    assert run(["SHIP"]) == ["ERR bad command"]
    assert run(["CANCEL o1 extra"]) == ["ERR bad command"]
    assert run(["RESERVE o1 a"]) == ["ERR bad command"]
    assert run(["STOCK a b"]) == ["ERR bad command"]
    # missing qty token is a bad-command case, not a bad-qty case
    assert run(["ADD a "]) == ["ERR bad command"]

    # Rule: ADD with bad Q -> ERR qty
    for bad in ["0", "05", "+5", "-1", "abc", "00", "007"]:
        assert run(["ADD a " + bad]) == ["ERR qty"], bad
    assert run(["ADD a 5"]) == ["OK"]

    # Rule: RESERVE order exists checked before qty
    assert run(["ADD a 5", "RESERVE o1 a 2", "RESERVE o1 a 0"]) == ["OK", "OK", "ERR order exists"]

    # Rule: RESERVE bad qty
    assert run(["ADD a 5", "RESERVE o1 a 0"]) == ["OK", "ERR qty"]
    assert run(["ADD a 5", "RESERVE o1 a 05"]) == ["OK", "ERR qty"]

    # Rule: RESERVE unknown sku
    assert run(["RESERVE o1 a 1"]) == ["ERR unknown sku"]

    # Rule: RESERVE insufficient
    assert run(["ADD a 2", "RESERVE o1 a 3"]) == ["OK", "ERR insufficient"]

    # Rule: SHIP/CANCEL unknown order
    assert run(["SHIP o1"]) == ["ERR unknown order"]
    assert run(["CANCEL o1"]) == ["ERR unknown order"]

    # Rule: SHIP/CANCEL not reserved after shipped
    assert run(["ADD a 5", "RESERVE o1 a 2", "SHIP o1", "SHIP o1"]) == ["OK", "OK", "OK", "ERR not reserved"]
    assert run(["ADD a 5", "RESERVE o1 a 2", "CANCEL o1", "CANCEL o1"]) == ["OK", "OK", "OK", "ERR not reserved"]
    assert run(["ADD a 5", "RESERVE o1 a 2", "SHIP o1", "CANCEL o1"]) == ["OK", "OK", "OK", "ERR not reserved"]

    # Rule: order id can't be reused after cancel/ship
    assert run(["ADD a 5", "RESERVE o1 a 2", "CANCEL o1", "RESERVE o1 a 1"]) == ["OK", "OK", "OK", "ERR order exists"]
    assert run(["ADD a 5", "RESERVE o1 a 2", "SHIP o1", "RESERVE o1 a 1"]) == ["OK", "OK", "OK", "ERR order exists"]

    # Rule: STOCK unknown sku
    assert run(["STOCK a"]) == ["ERR unknown sku"]

    # Rule: STOCK output A R
    assert run(["ADD a 5", "RESERVE o1 a 3", "STOCK a"]) == ["OK", "OK", "2 3"]

    # Rule: SHIP removes units from stock
    assert run(["ADD a 5", "RESERVE o1 a 3", "SHIP o1", "STOCK a"]) == ["OK", "OK", "OK", "2 0"]

    # Rule: CANCEL makes units available again
    assert run(["ADD a 5", "RESERVE o1 a 3", "CANCEL o1", "STOCK a"]) == ["OK", "OK", "OK", "5 0"]

    # Rule: blank lines skipped
    assert run(["", "ADD a 5", "", "STOCK a"]) == ["OK", "5 0"]

    # Example from task
    example_in = [
        "ADD a 5",
        "RESERVE o1 a 3",
        "STOCK a",
        "RESERVE o2 a 3",
        "SHIP o1",
        "STOCK a",
    ]
    assert run(example_in) == ["OK", "OK", "2 3", "ERR insufficient", "OK", "2 0"]

    # Edge: qty "1" valid, "10" valid, "01" invalid
    assert run(["ADD a 1", "ADD a 10"]) == ["OK", "OK"]
    assert run(["ADD a 01"]) == ["ERR qty"]

    # Edge: multiple skus independent
    assert run(["ADD a 5", "ADD b 5", "RESERVE o1 a 3", "STOCK b"]) == ["OK", "OK", "OK", "5 0"]

    # Edge: ADD creates sku, STOCK after
    assert run(["STOCK a", "ADD a 2", "STOCK a"]) == ["ERR unknown sku", "OK", "2 0"]

    # Edge: available never negative via rules
    assert run(["ADD a 3", "RESERVE o1 a 3", "STOCK a"]) == ["OK", "OK", "0 3"]


def main():
    lines = sys.stdin.read().splitlines()
    for r in run(lines):
        print(r)


if __name__ == "__main__":
    selftest()
    main()
