import sys

STOCK = {}
ORDER_TO_SKU = {}
ORDER_QTY = {}
RESERVED = set()  # orders that are reserved (not shipped/cancelled)
USED_ORDERS = set()  # all order ids ever used


def is_valid_qty(s):
    if not s or not s.isdigit():
        return False
    if s[0] == '0':
        return False
    return int(s) > 0


def do_add(sku, qty):
    STOCK[sku] = STOCK.get(sku, 0) + qty


def available(sku):
    total = STOCK.get(sku, 0)
    held = 0
    for o in RESERVED:
        if ORDER_TO_SKU[o] == sku:
            held += ORDER_QTY[o]
    return total - held


def do_reserve(order, sku, qty):
    if order in USED_ORDERS:
        return "ERR order exists"
    if not is_valid_qty(qty):
        return "ERR qty"
    if sku not in STOCK:
        return "ERR unknown sku"
    q = int(qty)
    if q > available(sku):
        return "ERR insufficient"
    USED_ORDERS.add(order)
    ORDER_TO_SKU[order] = sku
    ORDER_QTY[order] = q
    RESERVED.add(order)
    return "OK"


def do_ship(order):
    if order not in USED_ORDERS:
        return "ERR unknown order"
    if order not in RESERVED:
        return "ERR not reserved"
    RESERVED.discard(order)
    return "OK"


def do_cancel(order):
    if order not in USED_ORDERS:
        return "ERR unknown order"
    if order not in RESERVED:
        return "ERR not reserved"
    RESERVED.discard(order)
    return "OK"


def do_stock(sku):
    if sku not in STOCK:
        return "ERR unknown sku"
    return f"{available(sku)} {sum(ORDER_QTY[o] for o in RESERVED if ORDER_TO_SKU[o]==sku)}"


def process(line):
    tokens = line.split()
    if not tokens:
        return None
    cmd = tokens[0]
    if cmd == "ADD":
        if len(tokens) != 3:
            return "ERR bad command"
        sku, qty = tokens[1], tokens[2]
        if not is_valid_qty(qty):
            return "ERR qty"
        do_add(sku, int(qty))
        return "OK"
    elif cmd == "RESERVE":
        if len(tokens) != 4:
            return "ERR bad command"
        return do_reserve(tokens[1], tokens[2], tokens[3])
    elif cmd == "SHIP":
        if len(tokens) != 2:
            return "ERR bad command"
        return do_ship(tokens[1])
    elif cmd == "CANCEL":
        if len(tokens) != 2:
            return "ERR bad command"
        return do_cancel(tokens[1])
    elif cmd == "STOCK":
        if len(tokens) != 2:
            return "ERR bad command"
        return do_stock(tokens[1])
    else:
        return "ERR bad command"


def reset():
    STOCK.clear()
    ORDER_TO_SKU.clear()
    ORDER_QTY.clear()
    RESERVED.clear()
    USED_ORDERS.clear()


def selftest():
    reset()
    # bad command: wrong number of tokens
    assert process("ADD a") == "ERR bad command"
    # bad command: unknown command
    assert process("FOO a 5") == "ERR bad command"
    # ADD bad qty: leading zero, sign, zero
    assert process("ADD a 05") == "ERR qty"
    assert process("ADD a +5") == "ERR qty"
    assert process("ADD a -1") == "ERR qty"
    assert process("ADD a 0") == "ERR qty"
    assert process("ADD a x") == "ERR qty"
    # ADD ok
    assert process("ADD a 5") == "OK"
    # RESERVE order exists
    assert process("RESERVE o1 a 2") == "OK"
    assert process("RESERVE o1 a 1") == "ERR order exists"
    # RESERVE bad qty
    assert process("RESERVE o2 a 0") == "ERR qty"
    # RESERVE unknown sku
    assert process("RESERVE o2 b 1") == "ERR unknown sku"
    # RESERVE insufficient
    assert process("RESERVE o2 a 4") == "ERR insufficient"
    # RESERVE ok
    assert process("RESERVE o2 a 3") == "OK"
    # STOCK available/held: 5 total, 2+3 held = 0 available, 5 held
    assert process("STOCK a") == "0 5"
    # SHIP unknown order
    assert process("SHIP nope") == "ERR unknown order"
    # SHIP ok
    assert process("SHIP o1") == "OK"
    # SHIP not reserved
    assert process("SHIP o1") == "ERR not reserved"
    # CANCEL unknown order
    assert process("CANCEL nope") == "ERR unknown order"
    # CANCEL ok
    assert process("CANCEL o2") == "OK"
    # CANCEL not reserved
    assert process("CANCEL o2") == "ERR not reserved"
    # STOCK unknown sku
    assert process("STOCK zzz") == "ERR unknown sku"
    # STOCK after ship+cancel: o1 shipped (2 units leave stock), o2 cancelled
    # stock = 5 - 2 = 3, held = 0
    assert process("STOCK a") == "3 0"
    # order id stays used after cancel/ship
    assert process("RESERVE o2 a 1") == "ERR order exists"
    # bad command for STOCK with extra tokens
    assert process("STOCK a b") == "ERR bad command"
    reset()


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        res = process(line)
        if res is not None:
            out.append(res)
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    selftest()
    main()
