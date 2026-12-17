import sys


def is_valid_qty(q):
    """Q must be a positive integer, no leading zero, no sign."""
    if not q:
        return False
    if not q.isdigit():
        return False
    if q[0] == '0':
        return False
    return int(q) > 0


class Warehouse:
    def __init__(self):
        self.stock = {}          # sku -> total units in warehouse
        self.orders = {}         # order id -> (sku, qty) for reserved orders
        self.used_orders = set() # order ids ever used

    def available(self, sku):
        total = self.stock.get(sku, 0)
        held = sum(q for (s, q) in self.orders.values() if s == sku)
        return total - held

    def handle(self, line):
        tokens = line.split()
        if not tokens:
            return None
        cmd = tokens[0]

        if cmd == 'ADD':
            if len(tokens) != 3:
                return 'ERR bad command'
            sku, q = tokens[1], tokens[2]
            if not is_valid_qty(q):
                return 'ERR qty'
            self.stock[sku] = self.stock.get(sku, 0) + int(q)
            return 'OK'

        if cmd == 'RESERVE':
            if len(tokens) != 4:
                return 'ERR bad command'
            order, sku, q = tokens[1], tokens[2], tokens[3]
            if order in self.used_orders:
                return 'ERR order exists'
            if not is_valid_qty(q):
                return 'ERR qty'
            if sku not in self.stock:
                return 'ERR unknown sku'
            qty = int(q)
            if qty > self.available(sku):
                return 'ERR insufficient'
            self.orders[order] = (sku, qty)
            self.used_orders.add(order)
            return 'OK'

        if cmd == 'SHIP':
            if len(tokens) != 2:
                return 'ERR bad command'
            order = tokens[1]
            if order not in self.used_orders:
                return 'ERR unknown order'
            if order not in self.orders:
                return 'ERR not reserved'
            sku, qty = self.orders.pop(order)
            self.stock[sku] -= qty
            return 'OK'

        if cmd == 'CANCEL':
            if len(tokens) != 2:
                return 'ERR bad command'
            order = tokens[1]
            if order not in self.used_orders:
                return 'ERR unknown order'
            if order not in self.orders:
                return 'ERR not reserved'
            del self.orders[order]
            return 'OK'

        if cmd == 'STOCK':
            if len(tokens) != 2:
                return 'ERR bad command'
            sku = tokens[1]
            if sku not in self.stock:
                return 'ERR unknown sku'
            return '%d %d' % (self.available(sku), self.stock[sku] - self.available(sku))

        return 'ERR bad command'


def run(lines):
    wh = Warehouse()
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        res = wh.handle(line)
        if res is not None:
            out.append(res)
    return out


def selftest():
    # Rule: blank lines are skipped.
    assert run(['', '   ', 'ADD a 5']) == ['OK']

    # Rule: unknown command / wrong token count -> ERR bad command.
    assert run(['FOO']) == ['ERR bad command']
    assert run(['ADD a']) == ['ERR bad command']
    assert run(['ADD a 5 extra']) == ['ERR bad command']
    assert run(['STOCK']) == ['ERR bad command']
    assert run(['SHIP o1 extra']) == ['ERR bad command']

    # Rule: ADD bad Q -> ERR qty (leading zero, sign, zero, non-digit, empty-ish).
    assert run(['ADD a 05']) == ['ERR qty']
    assert run(['ADD a +5']) == ['ERR qty']
    assert run(['ADD a -1']) == ['ERR qty']
    assert run(['ADD a 0']) == ['ERR qty']
    assert run(['ADD a x']) == ['ERR qty']

    # Rule: ADD valid creates sku, accumulates.
    assert run(['ADD a 5', 'ADD a 3', 'STOCK a']) == ['OK', 'OK', '8 0']

    # Rule: RESERVE order exists checked before qty.
    assert run(['ADD a 5', 'RESERVE o1 a 1', 'RESERVE o1 a 0']) == ['OK', 'OK', 'ERR order exists']

    # Rule: RESERVE qty checked before unknown sku.
    assert run(['RESERVE o1 zz 0']) == ['ERR qty']

    # Rule: RESERVE unknown sku (never added).
    assert run(['RESERVE o1 zz 1']) == ['ERR unknown sku']

    # Rule: RESERVE insufficient (Q > available).
    assert run(['ADD a 5', 'RESERVE o1 a 6']) == ['OK', 'ERR insufficient']

    # Rule: RESERVE exactly available is fine.
    assert run(['ADD a 5', 'RESERVE o1 a 5', 'STOCK a']) == ['OK', 'OK', '0 5']

    # Rule: available accounts for multiple reservations.
    assert run(['ADD a 10', 'RESERVE o1 a 3', 'RESERVE o2 a 4', 'STOCK a']) == \
        ['OK', 'OK', 'OK', '3 7']

    # Rule: SHIP unknown order.
    assert run(['SHIP o1']) == ['ERR unknown order']

    # Rule: SHIP ships reserved order, units leave stock.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'SHIP o1', 'STOCK a']) == \
        ['OK', 'OK', 'OK', '2 0']

    # Rule: SHIP twice -> not reserved.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'SHIP o1', 'SHIP o1']) == \
        ['OK', 'OK', 'OK', 'ERR not reserved']

    # Rule: shipped order id stays used.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'SHIP o1', 'RESERVE o1 a 1']) == \
        ['OK', 'OK', 'OK', 'ERR order exists']

    # Rule: CANCEL unknown order.
    assert run(['CANCEL o1']) == ['ERR unknown order']

    # Rule: CANCEL releases units.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'CANCEL o1', 'STOCK a']) == \
        ['OK', 'OK', 'OK', '5 0']

    # Rule: CANCEL twice -> not reserved.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'CANCEL o1', 'CANCEL o1']) == \
        ['OK', 'OK', 'OK', 'ERR not reserved']

    # Rule: cancelled order id stays used.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'CANCEL o1', 'RESERVE o1 a 1']) == \
        ['OK', 'OK', 'OK', 'ERR order exists']

    # Rule: STOCK unknown sku.
    assert run(['STOCK zz']) == ['ERR unknown sku']

    # Rule: STOCK prints available and reserved.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'STOCK a']) == ['OK', 'OK', '2 3']

    # Rule: STOCK after ship shows 0 reserved.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'SHIP o1', 'STOCK a']) == \
        ['OK', 'OK', 'OK', '2 0']

    # Rule: STOCK after cancel shows all available.
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'CANCEL o1', 'STOCK a']) == \
        ['OK', 'OK', 'OK', '5 0']

    # Rule: multiple skus independent.
    assert run(['ADD a 5', 'ADD b 2', 'RESERVE o1 a 2', 'RESERVE o2 b 1', 'STOCK a', 'STOCK b']) == \
        ['OK', 'OK', 'OK', 'OK', '3 2', '1 1']

    # Rule: can ship one order while another remains.
    # ADD a 10 -> stock 10; RESERVE o1 3, RESERVE o2 4 (held 7, avail 3);
    # SHIP o1 -> stock 7, held o2 4 -> avail 3, reserved 4.
    assert run(['ADD a 10', 'RESERVE o1 a 3', 'RESERVE o2 a 4', 'SHIP o1', 'STOCK a']) == \
        ['OK', 'OK', 'OK', 'OK', '3 4']

    # Rule: can cancel one order while another remains.
    assert run(['ADD a 10', 'RESERVE o1 a 3', 'RESERVE o2 a 4', 'CANCEL o1', 'STOCK a']) == \
        ['OK', 'OK', 'OK', 'OK', '10 4']

    # Rule: example from task.
    assert run([
        'ADD a 5',
        'RESERVE o1 a 3',
        'STOCK a',
        'RESERVE o2 a 3',
        'SHIP o1',
        'STOCK a',
    ]) == ['OK', 'OK', '2 3', 'ERR insufficient', 'OK', '2 0']


if __name__ == "__main__":
    selftest()
    out = run(sys.stdin.readlines())
    if out:
        sys.stdout.write('\n'.join(out) + '\n')
