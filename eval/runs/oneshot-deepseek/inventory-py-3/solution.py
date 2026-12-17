import sys

def is_valid_qty(s):
    if not s:
        return False
    if s[0] == '0':
        return False
    return s.isdigit()

def main():
    stock = {}
    reserved = {}  # order -> (sku, qty)
    used_orders = set()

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
            sku = tokens[1]
            q = tokens[2]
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
            order = tokens[1]
            sku = tokens[2]
            q = tokens[3]
            if order in used_orders:
                out.append('ERR order exists')
                continue
            if not is_valid_qty(q):
                out.append('ERR qty')
                continue
            q = int(q)
            if sku not in stock:
                out.append('ERR unknown sku')
                continue
            held = sum(v for (s, v) in reserved.values() if s == sku)
            available = stock[sku] - held
            if q > available:
                out.append('ERR insufficient')
                continue
            reserved[order] = (sku, q)
            used_orders.add(order)
            out.append('OK')

        elif cmd == 'SHIP':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in used_orders:
                out.append('ERR unknown order')
                continue
            if order not in reserved:
                out.append('ERR not reserved')
                continue
            sku, q = reserved.pop(order)
            stock[sku] -= q
            out.append('OK')

        elif cmd == 'CANCEL':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            order = tokens[1]
            if order not in used_orders:
                out.append('ERR unknown order')
                continue
            if order not in reserved:
                out.append('ERR not reserved')
                continue
            del reserved[order]
            out.append('OK')

        elif cmd == 'STOCK':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            sku = tokens[1]
            if sku not in stock:
                out.append('ERR unknown sku')
                continue
            held = sum(v for (s, v) in reserved.values() if s == sku)
            available = stock[sku] - held
            out.append(f'{available} {held}')

        else:
            out.append('ERR bad command')

    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
