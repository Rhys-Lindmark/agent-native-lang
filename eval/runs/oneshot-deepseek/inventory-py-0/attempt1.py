import sys


def is_valid_qty(s):
    if not s:
        return False
    if s[0] == '0':
        return False
    if not s.isdigit():
        return False
    return True


def main():
    stock = {}
    orders = {}  # order id -> (sku, qty, status) status: 'reserved', 'shipped', 'cancelled'
    out = []

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        tokens = line.split()
        cmd = tokens[0]

        if cmd == 'ADD':
            if len(tokens) != 3:
                out.append('ERR bad command')
                continue
            sku, q = tokens[1], tokens[2]
            if not is_valid_qty(q):
                out.append('ERR qty')
                continue
            q = int(q)
            stock[sku] = stock.get(sku, 0) + q
            out.append('OK')

        elif cmd == 'RESERVE':
            if len(tokens) != 4:
                out.append('ERR bad command')
                continue
            order, sku, q = tokens[1], tokens[2], tokens[3]
            if order in orders:
                out.append('ERR order exists')
                continue
            if not is_valid_qty(q):
                out.append('ERR qty')
                continue
            if sku not in stock:
                out.append('ERR unknown sku')
                continue
            q = int(q)
            held = sum(v[1] for v in orders.values() if v[0] == sku and v[2] == 'reserved')
            available = stock[sku] - held
            if q > available:
                out.append('ERR insufficient')
                continue
            orders[order] = (sku, q, 'reserved')
            out.append('OK')

        elif cmd == 'SHIP':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in orders:
                out.append('ERR unknown order')
                continue
            sku, q, status = orders[order]
            if status != 'reserved':
                out.append('ERR not reserved')
                continue
            stock[sku] -= q
            orders[order] = (sku, q, 'shipped')
            out.append('OK')

        elif cmd == 'CANCEL':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in orders:
                out.append('ERR unknown order')
                continue
            sku, q, status = orders[order]
            if status != 'reserved':
                out.append('ERR not reserved')
                continue
            orders[order] = (sku, q, 'cancelled')
            out.append('OK')

        elif cmd == 'STOCK':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            sku = tokens[1]
            if sku not in stock:
                out.append('ERR unknown sku')
                continue
            held = sum(v[1] for v in orders.values() if v[0] == sku and v[2] == 'reserved')
            available = stock[sku] - held
            out.append(f'{available} {held}')

        else:
            out.append('ERR bad command')

    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == '__main__':
    main()
