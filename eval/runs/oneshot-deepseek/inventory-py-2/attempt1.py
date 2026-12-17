import sys


def is_valid_qty(s: str) -> bool:
    if not s:
        return False
    if s[0] == '0':
        return False
    if not s.isdigit():
        return False
    return True


def main():
    stock = {}
    reserved = {}
    order_status = {}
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
            qty = int(q)
            stock[sku] = stock.get(sku, 0) + qty
            out.append('OK')

        elif cmd == 'RESERVE':
            if len(tokens) != 4:
                out.append('ERR bad command')
                continue
            order, sku, q = tokens[1], tokens[2], tokens[3]
            if order in order_status:
                out.append('ERR order exists')
                continue
            if not is_valid_qty(q):
                out.append('ERR qty')
                continue
            qty = int(q)
            if sku not in stock:
                out.append('ERR unknown sku')
                continue
            avail = stock[sku] - reserved.get(sku, 0)
            if qty > avail:
                out.append('ERR insufficient')
                continue
            reserved[sku] = reserved.get(sku, 0) + qty
            order_status[order] = ('reserved', sku, qty)
            out.append('OK')

        elif cmd == 'SHIP':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in order_status:
                out.append('ERR unknown order')
                continue
            status = order_status[order]
            if status[0] != 'reserved':
                out.append('ERR not reserved')
                continue
            _, sku, qty = status
            stock[sku] -= qty
            reserved[sku] -= qty
            order_status[order] = ('shipped', sku, qty)
            out.append('OK')

        elif cmd == 'CANCEL':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in order_status:
                out.append('ERR unknown order')
                continue
            status = order_status[order]
            if status[0] != 'reserved':
                out.append('ERR not reserved')
                continue
            _, sku, qty = status
            reserved[sku] -= qty
            order_status[order] = ('cancelled', sku, qty)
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

    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == '__main__':
    main()
