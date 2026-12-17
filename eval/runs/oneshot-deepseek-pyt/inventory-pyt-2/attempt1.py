import sys


def is_valid_qty(s):
    if not s or not s.isdigit():
        return False
    if len(s) > 1 and s[0] == '0':
        return False
    return int(s) > 0


class Warehouse:
    def __init__(self):
        self.stock = {}          # sku -> total units in stock
        self.orders = {}         # order id -> (sku, qty, status)
        # status: 'reserved', 'shipped', 'cancelled'

    def available(self, sku):
        total = self.stock.get(sku, 0)
        held = 0
        for oid, (osku, qty, status) in self.orders.items():
            if osku == sku and status == 'reserved':
                held += qty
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
            oid, sku, q = tokens[1], tokens[2], tokens[3]
            if oid in self.orders:
                return 'ERR order exists'
            if not is_valid_qty(q):
                return 'ERR qty'
            if sku not in self.stock:
                return 'ERR unknown sku'
            qty = int(q)
            if qty > self.available(sku):
                return 'ERR insufficient'
            self.orders[oid] = (sku, qty, 'reserved')
            return 'OK'

        if cmd == 'SHIP':
            if len(tokens) != 2:
                return 'ERR bad command'
            oid = tokens[1]
            if oid not in self.orders:
                return 'ERR unknown order'
            sku, qty, status = self.orders[oid]
            if status != 'reserved':
                return 'ERR not reserved'
            self.stock[sku] -= qty
            self.orders[oid] = (sku, qty, 'shipped')
            return 'OK'

        if cmd == 'CANCEL':
            if len(tokens) != 2:
                return 'ERR bad command'
            oid = tokens[1]
            if oid not in self.orders:
                return 'ERR unknown order'
            sku, qty, status = self.orders[oid]
            if status != 'reserved':
                return 'ERR not reserved'
            self.orders[oid] = (sku, qty, 'cancelled')
            return 'OK'

        if cmd == 'STOCK':
            if len(tokens) != 2:
                return 'ERR bad command'
            sku = tokens[1]
            if sku not in self.stock:
                return 'ERR unknown sku'
            avail = self.available(sku)
            held = self.stock[sku] - avail
            return f'{avail} {held}'

        return 'ERR bad command'


def run(lines):
    w = Warehouse()
    out = []
    for line in lines:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        res = w.handle(line)
        if res is not None:
            out.append(res)
    return out


def selftest():
    # valid qty
    assert is_valid_qty('5') is True
    assert is_valid_qty('10') is True
    assert is_valid_qty('0') is False
    assert is_valid_qty('05') is False
    assert is_valid_qty('+5') is False
    assert is_valid_qty('-1') is False
    assert is_valid_qty('') is False
    assert is_valid_qty('a') is False

    # bad command / wrong tokens
    w = Warehouse()
    assert w.handle('FOO') == 'ERR bad command'
    assert w.handle('ADD a') == 'ERR bad command'
    assert w.handle('ADD a 5 6') == 'ERR bad command'
    assert w.handle('') is None
    assert w.handle('   ') is None

    # ADD qty
    w = Warehouse()
    assert w.handle('ADD a 0') == 'ERR qty'
    assert w.handle('ADD a 05') == 'ERR qty'
    assert w.handle('ADD a -1') == 'ERR qty'
    assert w.handle('ADD a 5') == 'OK'
    assert w.handle('ADD a 3') == 'OK'

    # STOCK
    assert w.handle('STOCK a') == '8 0'
    assert w.handle('STOCK b') == 'ERR unknown sku'
    assert w.handle('STOCK') == 'ERR bad command'

    # RESERVE order exists check first
    assert w.handle('RESERVE o1 a 3') == 'OK'
    assert w.handle('RESERVE o1 a 0') == 'ERR order exists'
    assert w.handle('RESERVE o1 zz 3') == 'ERR order exists'

    # RESERVE qty before unknown sku
    assert w.handle('RESERVE o2 zz 0') == 'ERR qty'
    assert w.handle('RESERVE o2 zz 3') == 'ERR unknown sku'

    # RESERVE insufficient
    assert w.handle('RESERVE o2 a 100') == 'ERR insufficient'
    assert w.handle('STOCK a') == '5 3'

    # SHIP
    assert w.handle('SHIP o1') == 'OK'
    assert w.handle('STOCK a') == '5 0'
    assert w.handle('SHIP o1') == 'ERR not reserved'
    assert w.handle('SHIP nope') == 'ERR unknown order'
    assert w.handle('SHIP') == 'ERR bad command'

    # CANCEL
    assert w.handle('RESERVE o3 a 2') == 'OK'
    assert w.handle('STOCK a') == '3 2'
    assert w.handle('CANCEL o3') == 'OK'
    assert w.handle('STOCK a') == '5 0'
    assert w.handle('CANCEL o3') == 'ERR not reserved'
    assert w.handle('CANCEL nope') == 'ERR unknown order'
    assert w.handle('CANCEL') == 'ERR bad command'

    # cancelled/shipped ids stay used
    assert w.handle('RESERVE o3 a 1') == 'ERR order exists'
    assert w.handle('RESERVE o1 a 1') == 'ERR order exists'

    # example
    lines = [
        'ADD a 5',
        'RESERVE o1 a 3',
        'STOCK a',
        'RESERVE o2 a 3',
        'SHIP o1',
        'STOCK a',
    ]
    assert run(lines) == ['OK', 'OK', '2 3', 'ERR insufficient', 'OK', '2 0']


if __name__ == '__main__':
    selftest()
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        w = Warehouse()  # not used; placeholder
        break
    # proper run
    data = sys.stdin.read() if False else None
    # Since we may have consumed nothing above, just read all lines:
    # Re-implement straightforwardly:
    pass
