import sys


def is_valid_qty(s):
    if not s:
        return False
    if s[0] in '+0':
        return False
    for c in s:
        if not ('0' <= c <= '9'):
            return False
    return True


def main():
    stock = {}
    orders = {}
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
            stock[sku] = stock.get(sku, 0) + int(q)
            out.append('OK')

        elif cmd == 'RESERVE':
            if len(tokens) != 4:
                out.append('ERR bad command')
                continue
            oid, sku, q = tokens[1], tokens[2], tokens[3]
            if oid in orders:
                out.append('ERR order exists')
                continue
            if not is_valid_qty(q):
                out.append('ERR qty')
                continue
            if sku not in stock:
                out.append('ERR unknown sku')
                continue
            qty = int(q)
            available = stock[sku] - sum(
                v for k, v in orders.items() if k != oid and v[0] == sku and v[1] == 'reserved'
            ) if False else stock[sku] - sum(
                v[1] for k, v in orders.items() if v[0] == sku and v[2] == 'reserved'
            )
            if qty > available:
                out.append('ERR insufficient')
                continue
            orders[oid] = (sku, qty, 'reserved')
            out.append('OK')

        elif cmd == 'SHIP' or cmd == 'CANCEL':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            oid = tokens[1]
            if oid not in orders:
                out.append('ERR unknown order')
                continue
            sku, qty, state = orders[oid]
            if state != 'reserved':
                out.append('ERR not reserved')
                continue
            if cmd == 'SHIP':
                stock[sku] -= qty
                orders[oid] = (sku, qty, 'shipped')
            else:
                orders[oid] = (sku, qty, 'cancelled')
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
            out.append(f'{stock[sku] - held} {held}')

        else:
            out.append('ERR bad command')

    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == '__main__':
    main()
