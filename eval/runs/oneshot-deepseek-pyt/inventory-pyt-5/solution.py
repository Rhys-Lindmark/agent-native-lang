import sys


def valid_qty(s):
    if not s or not s.isascii() or not s.isdigit():
        return False
    if s[0] == '0':
        return False
    return True


class Warehouse:
    def __init__(self):
        self.stock = {}       # sku -> total units in warehouse (available + held)
        self.orders = {}      # order_id -> (sku, qty, status) status: 'reserved','shipped','cancelled'
        self.held = {}        # sku -> units held by reserved orders

    def add(self, sku, q):
        self.stock[sku] = self.stock.get(sku, 0) + q
        return "OK"

    def available(self, sku):
        return self.stock.get(sku, 0) - self.held.get(sku, 0)

    def reserve(self, order, sku, q):
        if order in self.orders:
            return "ERR order exists"
        if not valid_qty(q):
            return "ERR qty"
        if sku not in self.stock:
            return "ERR unknown sku"
        qn = int(q)
        if qn > self.available(sku):
            return "ERR insufficient"
        self.orders[order] = [sku, qn, 'reserved']
        self.held[sku] = self.held.get(sku, 0) + qn
        return "OK"

    def ship(self, order):
        if order not in self.orders:
            return "ERR unknown order"
        rec = self.orders[order]
        if rec[2] != 'reserved':
            return "ERR not reserved"
        sku, qn, _ = rec
        self.held[sku] -= qn
        self.stock[sku] -= qn
        rec[2] = 'shipped'
        return "OK"

    def cancel(self, order):
        if order not in self.orders:
            return "ERR unknown order"
        rec = self.orders[order]
        if rec[2] != 'reserved':
            return "ERR not reserved"
        sku, qn, _ = rec
        self.held[sku] -= qn
        rec[2] = 'cancelled'
        return "OK"

    def stock_query(self, sku):
        if sku not in self.stock:
            return "ERR unknown sku"
        return f"{self.available(sku)} {self.held.get(sku, 0)}"


def process_line(line, wh):
    tokens = line.split()
    if not tokens:
        return None
    cmd = tokens[0]
    if cmd == "ADD":
        if len(tokens) != 3:
            return "ERR bad command"
        sku, q = tokens[1], tokens[2]
        if not valid_qty(q):
            return "ERR qty"
        return wh.add(sku, int(q))
    elif cmd == "RESERVE":
        if len(tokens) != 4:
            return "ERR bad command"
        return wh.reserve(tokens[1], tokens[2], tokens[3])
    elif cmd == "SHIP":
        if len(tokens) != 2:
            return "ERR bad command"
        return wh.ship(tokens[1])
    elif cmd == "CANCEL":
        if len(tokens) != 2:
            return "ERR bad command"
        return wh.cancel(tokens[1])
    elif cmd == "STOCK":
        if len(tokens) != 2:
            return "ERR bad command"
        return wh.stock_query(tokens[1])
    else:
        return "ERR bad command"


def selftest():
    # valid_qty rules
    assert valid_qty("5") is True
    assert valid_qty("1") is True
    assert valid_qty("10") is True
    assert valid_qty("05") is False
    assert valid_qty("0") is False
    assert valid_qty("+5") is False
    assert valid_qty("-1") is False
    assert valid_qty("") is False
    assert valid_qty("1.5") is False
    assert valid_qty("abc") is False

    # ADD creates and accumulates
    wh = Warehouse()
    assert wh.add("a", 5) == "OK"
    assert wh.add("a", 2) == "OK"
    assert wh.stock_query("a") == "7 0"

    # RESERVE success and availability
    wh = Warehouse()
    wh.add("a", 5)
    assert wh.reserve("o1", "a", "3") == "OK"
    assert wh.stock_query("a") == "2 3"

    # RESERVE insufficient
    assert wh.reserve("o2", "a", "3") == "ERR insufficient"

    # RESERVE order exists (even after ship/cancel)
    assert wh.reserve("o1", "a", "1") == "ERR order exists"
    wh.ship("o1")
    assert wh.reserve("o1", "a", "1") == "ERR order exists"
    wh2 = Warehouse()
    wh2.add("a", 5)
    wh2.reserve("x", "a", "1")
    wh2.cancel("x")
    assert wh2.reserve("x", "a", "1") == "ERR order exists"

    # RESERVE bad qty
    wh3 = Warehouse()
    wh3.add("a", 5)
    assert wh3.reserve("o", "a", "05") == "ERR qty"
    assert wh3.reserve("o", "a", "0") == "ERR qty"
    assert wh3.reserve("o", "a", "+5") == "ERR qty"
    assert wh3.reserve("o", "a", "-1") == "ERR qty"

    # RESERVE unknown sku
    assert wh3.reserve("o", "zzz", "1") == "ERR unknown sku"

    # SHIP releases stock
    wh4 = Warehouse()
    wh4.add("a", 5)
    wh4.reserve("o1", "a", "3")
    assert wh4.ship("o1") == "OK"
    assert wh4.stock_query("a") == "2 0"

    # SHIP unknown order
    assert wh4.ship("nope") == "ERR unknown order"
    # SHIP not reserved (already shipped)
    assert wh4.ship("o1") == "ERR not reserved"

    # CANCEL releases hold
    wh5 = Warehouse()
    wh5.add("a", 5)
    wh5.reserve("o1", "a", "3")
    assert wh5.cancel("o1") == "OK"
    assert wh5.stock_query("a") == "5 0"
    # CANCEL not reserved
    assert wh5.cancel("o1") == "ERR not reserved"
    # CANCEL unknown order
    assert wh5.cancel("nope") == "ERR unknown order"

    # STOCK unknown sku
    wh6 = Warehouse()
    assert wh6.stock_query("a") == "ERR unknown sku"

    # bad command handling
    wh7 = Warehouse()
    assert process_line("ADD a", wh7) == "ERR bad command"
    assert process_line("ADD a 5 extra", wh7) == "ERR bad command"
    assert process_line("RESERVE o a", wh7) == "ERR bad command"
    assert process_line("SHIP", wh7) == "ERR bad command"
    assert process_line("CANCEL o extra", wh7) == "ERR bad command"
    assert process_line("STOCK", wh7) == "ERR bad command"
    assert process_line("FOO a 1", wh7) == "ERR bad command"
    assert process_line("ADD a 5", wh7) == "OK"
    assert process_line("ADD a 05", wh7) == "ERR qty"

    # Order of checks for RESERVE: order exists before qty
    wh8 = Warehouse()
    wh8.add("a", 5)
    wh8.reserve("o", "a", "1")
    assert wh8.reserve("o", "a", "bad") == "ERR order exists"

    # RESERVE qty before unknown sku
    wh9 = Warehouse()
    assert wh9.reserve("o", "zzz", "bad") == "ERR qty"
    # RESERVE unknown sku before insufficient (sku never added)
    assert wh9.reserve("o", "zzz", "1") == "ERR unknown sku"

    # Example flow
    whE = Warehouse()
    assert process_line("ADD a 5", whE) == "OK"
    assert process_line("RESERVE o1 a 3", whE) == "OK"
    assert process_line("STOCK a", whE) == "2 3"
    assert process_line("RESERVE o2 a 3", whE) == "ERR insufficient"
    assert process_line("SHIP o1", whE) == "OK"
    assert process_line("STOCK a", whE) == "2 0"


def main():
    wh = Warehouse()
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        res = process_line(line, wh)
        if res is not None:
            out.append(res)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
