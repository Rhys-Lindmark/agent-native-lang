import sys


def is_valid_qty(token: str) -> bool:
    if not token:
        return False
    if token[0] == '0':
        return False
    for c in token:
        if c < '0' or c > '9':
            return False
    return True


def run(lines):
    stock = {}       # sku -> total units in warehouse (available + held)
    orders = {}      # order id -> (sku, qty, status) where status in {'reserved','shipped','cancelled'}
    out = []

    for raw in lines:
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
                v[1] for v in orders.values()
                if v[0] == sku and v[2] == 'reserved'
            )
            if qty > available:
                out.append('ERR insufficient')
                continue
            orders[oid] = (sku, qty, 'reserved')
            out.append('OK')

        elif cmd == 'SHIP':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            oid = tokens[1]
            if oid not in orders:
                out.append('ERR unknown order')
                continue
            sku, qty, status = orders[oid]
            if status != 'reserved':
                out.append('ERR not reserved')
                continue
            stock[sku] -= qty
            orders[oid] = (sku, qty, 'shipped')
            out.append('OK')

        elif cmd == 'CANCEL':
            if len(tokens) != 2:
                out.append('ERR bad command')
                continue
            oid = tokens[1]
            if oid not in orders:
                out.append('ERR unknown order')
                continue
            sku, qty, status = orders[oid]
            if status != 'reserved':
                out.append('ERR not reserved')
                continue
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
            held = sum(
                v[1] for v in orders.values()
                if v[0] == sku and v[2] == 'reserved'
            )
            available = stock[sku] - held
            out.append(f'{available} {held}')

        else:
            out.append('ERR bad command')

    return out


def selftest():
    # Rule: valid qty format
    assert is_valid_qty('5')
    assert is_valid_qty('10')
    assert not is_valid_qty('05')
    assert not is_valid_qty('+5')
    assert not is_valid_qty('0')
    assert not is_valid_qty('-1')
    assert not is_valid_qty('')

    # Basic ADD/STOCK
    assert run(['ADD a 5', 'STOCK a']) == ['OK', '5 0']

    # RESERVE reduces availability
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'STOCK a']) == ['OK', 'OK', '2 3']

    # Insufficient
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'RESERVE o2 a 3']) == ['OK', 'OK', 'ERR insufficient']

    # SHIP removes from stock
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'SHIP o1', 'STOCK a']) == ['OK', 'OK', 'OK', '2 0']

    # CANCEL returns availability
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'CANCEL o1', 'STOCK a']) == ['OK', 'OK', 'OK', '5 0']

    # Order id reuse blocked even after ship/cancel
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'SHIP o1', 'RESERVE o1 a 1']) == ['OK', 'OK', 'OK', 'ERR order exists']
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'CANCEL o1', 'RESERVE o1 a 1']) == ['OK', 'OK', 'OK', 'ERR order exists']

    # ERR order exists takes precedence over ERR qty
    assert run(['ADD a 5', 'RESERVE o1 a 3', 'RESERVE o1 a 0']) == ['OK', 'OK', 'ERR order exists']

    # ERR qty takes precedence over unknown sku
    assert run(['RESERVE o1 zz 0']) == ['ERR qty']

    # ERR unknown sku
    assert run(['RESERVE o1 zz 1']) == ['ERR unknown sku']

    # SHIP/CANCEL unknown order
    assert run(['SHIP o1']) == ['ERR unknown order']
    assert run(['CANCEL o1']) == ['ERR unknown order']

    # SHIP/CANCEL not reserved
    assert run(['ADD a 5', 'RESERVE o1 a 1', 'SHIP o1', 'SHIP o1']) == ['OK', 'OK', 'OK', 'ERR not reserved']
    assert run(['ADD a 5', 'RESERVE o1 a 1', 'CANCEL o1', 'CANCEL o1']) == ['OK', 'OK', 'OK', 'ERR not reserved']
    assert run(['ADD a 5', 'RESERVE o1 a 1', 'SHIP o1', 'CANCEL o1']) == ['OK', 'OK', 'OK', 'ERR not reserved']

    # STOCK unknown sku
    assert run(['STOCK zz']) == ['ERR unknown sku']

    # Bad command: wrong token count / unknown command
    assert run(['ADD a']) == ['ERR bad command']
    assert run(['ADD a 5 extra']) == ['ERR bad command']
    assert run(['FOO']) == ['ERR bad command']
    assert run(['']) == []

    # ADD bad qty
    assert run(['ADD a 05']) == ['ERR qty']
    assert run(['ADD a 0']) == ['ERR qty']

    # Example from task
    example = [
        'ADD a 5',
        'RESERVE o1 a 3',
        'STOCK a',
        'RESERVE o2 a 3',
        'SHIP o1',
        'STOCK a',
    ]
    assert run(example) == ['OK', 'OK', '2 3', 'ERR insufficient', 'OK', '2 0']

    # Multiple skus independent
    assert run(['ADD a 5', 'ADD b 2', 'RESERVE o1 a 1', 'STOCK b']) == ['OK', 'OK', 'OK', '2 0']


def main():
    data = sys.stdin.read().splitlines()
    for line in run(data):
        sys.stdout.write(line + '\n')


if __name__ == '__main__':
    main()
