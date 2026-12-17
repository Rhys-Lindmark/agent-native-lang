import sys


def is_valid_qty(s: str) -> bool:
    if not s:
        return False
    if not s.isdigit():
        return False
    if s[0] == '0':
        return False
    return True


def main():
    stock = {}          # sku -> total units in stock
    reserved = {}       # sku -> units held by reserved orders
    orders = {}         # order id -> (sku, qty, status) status in {'reserved','shipped','cancelled'}
    out = []

    for raw in sys.stdin:
        line = raw.strip()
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
            qty = int(q)
            stock[sku] = stock.get(sku, 0) + qty
            if sku not in reserved:
                reserved[sku] = 0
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
            qty = int(q)
            avail = stock[sku] - reserved.get(sku, 0)
            if qty > avail:
                out.append('ERR insufficient')
                continue
            reserved[sku] = reserved.get(sku, 0) + qty
            orders[order] = (sku, qty, 'reserved')
            out.append('OK')

        elif cmd == 'SHIP':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in orders:
                out.append('ERR unknown order')
                continue
            sku, qty, status = orders[order]
            if status != 'reserved':
                out.append('ERR not reserved')
                continue
            stock[sku] -= qty
            reserved[sku] -= qty
            orders[order] = (sku, qty, 'shipped')
            out.append('OK')

        elif cmd == 'CANCEL':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in orders:
                out.append('ERR unknown order')
                continue
            sku, qty, status = orders[order]
            if status != 'reserved':
                out.append('ERR not reserved')
                continue
            reserved[sku] -= qty
            orders[order] = (sku, qty, 'cancelled')
            out.append('OK')

        elif cmd == 'STOCK':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            sku = tokens[1]
            if sku not in stock:
                out.append('ERR unknown sku')
                continue
            r = reserved.get(sku, 0)
            a = stock[sku] - r
            out.append(f'{a} {r}')

        else:
            out.append('ERR bad command')

    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
