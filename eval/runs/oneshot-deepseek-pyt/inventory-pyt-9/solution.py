import sys


def is_valid_qty(q):
    if not q:
        return False
    if not q.isdigit():
        return False
    if q[0] == '0':
        return False
    return True


class Warehouse:
    def __init__(self):
        self.stock = {}       # sku -> total units added
        self.reserved = {}    # order -> (sku, qty)
        self.used_orders = set()  # all order ids ever used

    def process(self, line):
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
            self.used_orders.add(order)
            self.reserved[order] = (sku, qty)
            return 'OK'

        if cmd == 'SHIP':
            if len(tokens) != 2:
                return 'ERR bad command'
            order = tokens[1]
            if order not in self.used_orders:
                return 'ERR unknown order'
            if order not in self.reserved:
                return 'ERR not reserved'
            sku, qty = self.reserved.pop(order)
            self.stock[sku] -= qty
            return 'OK'

        if cmd == 'CANCEL':
            if len(tokens) != 2:
                return 'ERR bad command'
            order = tokens[1]
            if order not in self.used_orders:
                return 'ERR unknown order'
            if order not in self.reserved:
                return 'ERR not reserved'
            self.reserved.pop(order)
            return 'OK'

        if cmd == 'STOCK':
            if len(tokens) != 2:
                return 'ERR bad command'
            sku = tokens[1]
            if sku not in self.stock:
                return 'ERR unknown sku'
            a = self.available(sku)
            r = self.held(sku)
            return f'{a} {r}'

        return 'ERR bad command'

    def available(self, sku):
        return self.stock.get(sku, 0) - self.held(sku)

    def held(self, sku):
        total = 0
        for s, q in self.reserved.values():
            if s == sku:
                total += q
        return total


def run(lines):
    w = Warehouse()
    out = []
    for line in lines:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        res = w.process(line)
        if res is not None:
            out.append(res)
    return out


def selftest():
    # qty validation
    assert is_valid_qty('5')
    assert is_valid_qty('100')
    assert not is_valid_qty('05')
    assert not is_valid_qty('+5')
    assert not is_valid_qty('0')
    assert not is_valid_qty('-1')
    assert not is_valid_qty('')
    assert not is_valid_qty('abc')

    # basic add / stock
    w = Warehouse()
    assert w.process('ADD a 5') == 'OK'
    assert w.process('STOCK a') == '5 0'

    # reserve reduces available
    assert w.process('RESERVE o1 a 3') == 'OK'
    assert w.process('STOCK a') == '2 3'

    # insufficient
    assert w.process('RESERVE o2 a 3') == 'ERR insufficient'

    # order exists
    assert w.process('RESERVE o1 a 1') == 'ERR order exists'

    # ship
    assert w.process('SHIP o1') == 'OK'
    assert w.process('STOCK a') == '2 0'

    # not reserved after ship
    assert w.process('SHIP o1') == 'ERR not reserved'
    assert w.process('CANCEL o1') == 'ERR not reserved'

    # unknown order
    assert w.process('SHIP nope') == 'ERR unknown order'
    assert w.process('CANCEL nope') == 'ERR unknown order'

    # cancel restores availability
    w2 = Warehouse()
    assert w2.process('ADD b 10') == 'OK'
    assert w2.process('RESERVE r1 b 4') == 'OK'
    assert w2.process('STOCK b') == '6 4'
    assert w2.process('CANCEL r1') == 'OK'
    assert w2.process('STOCK b') == '10 0'
    assert w2.process('CANCEL r1') == 'ERR not reserved'
    # cancelled id still used
    assert w2.process('RESERVE r1 b 1') == 'ERR order exists'

    # unknown sku
    assert w2.process('STOCK zzz') == 'ERR unknown sku'
    assert w2.process('RESERVE new zzz 1') == 'ERR unknown sku'

    # bad qty on ADD and RESERVE
    assert w2.process('ADD c 0') == 'ERR qty'
    assert w2.process('ADD c 05') == 'ERR qty'
    assert w2.process('ADD c -1') == 'ERR qty'
    assert w2.process('ADD c +5') == 'ERR qty'
    assert w2.process('ADD c x') == 'ERR qty'
    assert w2.process('RESERVE o c 0') == 'ERR qty'
    assert w2.process('RESERVE o c 05') == 'ERR qty'

    # bad command
    assert w2.process('FOO') == 'ERR bad command'
    assert w2.process('ADD a') == 'ERR bad command'
    assert w2.process('ADD a 1 2') == 'ERR bad command'
    assert w2.process('RESERVE o a') == 'ERR bad command'
    assert w2.process('SHIP') == 'ERR bad command'
    assert w2.process('SHIP a b') == 'ERR bad command'
    assert w2.process('CANCEL') == 'ERR bad command'
    assert w2.process('STOCK') == 'ERR bad command'
    assert w2.process('STOCK a b') == 'ERR bad command'

    # reserve order precedence: order exists before qty
    w3 = Warehouse()
    assert w3.process('ADD d 5') == 'OK'
    assert w3.process('RESERVE x d 1') == 'OK'
    assert w3.process('RESERVE x d 0') == 'ERR order exists'

    # qty before unknown sku
    assert w3.process('RESERVE y nope 0') == 'ERR qty'
    assert w3.process('RESERVE y nope 1') == 'ERR unknown sku'

    # multiple skus independent
    w4 = Warehouse()
    assert w4.process('ADD p 3') == 'OK'
    assert w4.process('ADD q 4') == 'OK'
    assert w4.process('RESERVE r p 2') == 'OK'
    assert w4.process('RESERVE s q 4') == 'OK'
    assert w4.process('STOCK p') == '1 2'
    assert w4.process('STOCK q') == '0 4'
    assert w4.process('SHIP s') == 'OK'
    assert w4.process('STOCK q') == '0 0'

    # example from task
    example_in = [
        'ADD a 5',
        'RESERVE o1 a 3',
        'STOCK a',
        'RESERVE o2 a 3',
        'SHIP o1',
        'STOCK a',
    ]
    assert run(example_in) == ['OK', 'OK', '2 3', 'ERR insufficient', 'OK', '2 0']

    # blank lines skipped
    assert run(['', 'ADD a 1', '   ', 'STOCK a']) == ['OK', '1 0']


def main():
    out = run(sys.stdin)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
