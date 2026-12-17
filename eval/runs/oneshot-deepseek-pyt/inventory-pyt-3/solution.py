import sys


def is_valid_qty(s):
    if not s:
        return False
    if s[0] == '0':
        return len(s) == 1 and False  # "0" is invalid too
    for c in s:
        if not ('0' <= c <= '9'):
            return False
    return True


def process_command(cmd, stock, orders):
    # stock: dict sku -> total units (available + reserved)
    # orders: dict order_id -> (sku, qty, status) status in {'reserved','shipped','cancelled'}
    tokens = cmd.split()
    if not tokens:
        return None  # blank line handled by caller

    name = tokens[0]

    if name == "ADD":
        if len(tokens) != 3:
            return "ERR bad command"
        sku, q = tokens[1], tokens[2]
        if not is_valid_qty(q):
            return "ERR qty"
        stock[sku] = stock.get(sku, 0) + int(q)
        return "OK"

    if name == "RESERVE":
        if len(tokens) != 4:
            return "ERR bad command"
        order, sku, q = tokens[1], tokens[2], tokens[3]
        if order in orders:
            return "ERR order exists"
        if not is_valid_qty(q):
            return "ERR qty"
        if sku not in stock:
            return "ERR unknown sku"
        qty = int(q)
        # available = stock - reserved
        reserved = sum(v[1] for v in orders.values() if v[0] == sku and v[2] == 'reserved')
        available = stock[sku] - reserved
        if qty > available:
            return "ERR insufficient"
        orders[order] = (sku, qty, 'reserved')
        return "OK"

    if name == "SHIP":
        if len(tokens) != 2:
            return "ERR bad command"
        order = tokens[1]
        if order not in orders:
            return "ERR unknown order"
        sku, qty, status = orders[order]
        if status != 'reserved':
            return "ERR not reserved"
        stock[sku] -= qty
        orders[order] = (sku, qty, 'shipped')
        return "OK"

    if name == "CANCEL":
        if len(tokens) != 2:
            return "ERR bad command"
        order = tokens[1]
        if order not in orders:
            return "ERR unknown order"
        sku, qty, status = orders[order]
        if status != 'reserved':
            return "ERR not reserved"
        orders[order] = (sku, qty, 'cancelled')
        return "OK"

    if name == "STOCK":
        if len(tokens) != 2:
            return "ERR bad command"
        sku = tokens[1]
        if sku not in stock:
            return "ERR unknown sku"
        reserved = sum(v[1] for v in orders.values() if v[0] == sku and v[2] == 'reserved')
        available = stock[sku] - reserved
        return f"{available} {reserved}"

    return "ERR bad command"


def run_lines(lines):
    stock = {}
    orders = {}
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        out.append(process_command(line, stock, orders))
    return out


def selftest():
    # Rule: valid qty only positive integer no leading zero/sign
    assert is_valid_qty("5") is True
    assert is_valid_qty("05") is False
    assert is_valid_qty("+5") is False
    assert is_valid_qty("0") is False
    assert is_valid_qty("-1") is False
    assert is_valid_qty("") is False
    assert is_valid_qty("10") is True

    # Rule: bad command / wrong token count
    s, o = {}, {}
    assert process_command("FOO", s, o) == "ERR bad command"
    assert process_command("ADD a", s, o) == "ERR bad command"
    assert process_command("ADD a 1 2", s, o) == "ERR bad command"
    assert process_command("STOCK", s, o) == "ERR bad command"
    assert process_command("SHIP", s, o) == "ERR bad command"

    # Rule: ADD qty check
    s, o = {}, {}
    assert process_command("ADD a 0", s, o) == "ERR qty"
    assert process_command("ADD a 05", s, o) == "ERR qty"
    assert process_command("ADD a 5", s, o) == "OK"
    assert s == {"a": 5}

    # Rule: RESERVE order exists checked first
    s, o = {"a": 5}, {}
    assert process_command("RESERVE o1 a 3", s, o) == "OK"
    assert process_command("RESERVE o1 a x", s, o) == "ERR order exists"
    assert process_command("RESERVE o1 a 1", s, o) == "ERR order exists"

    # Rule: RESERVE qty before unknown sku
    s, o = {}, {}
    assert process_command("RESERVE o1 zz 0", s, o) == "ERR qty"
    assert process_command("RESERVE o1 zz 3", s, o) == "ERR unknown sku"

    # Rule: RESERVE insufficient
    s, o = {"a": 5}, {}
    assert process_command("RESERVE o1 a 3", s, o) == "OK"
    assert process_command("RESERVE o2 a 3", s, o) == "ERR insufficient"
    assert process_command("RESERVE o2 a 2", s, o) == "OK"

    # Rule: STOCK output and unknown sku
    s, o = {"a": 5}, {}
    process_command("RESERVE o1 a 3", s, o)
    assert process_command("STOCK a", s, o) == "2 3"
    assert process_command("STOCK zz", s, o) == "ERR unknown sku"

    # Rule: SHIP flow
    s, o = {"a": 5}, {}
    process_command("RESERVE o1 a 3", s, o)
    assert process_command("SHIP o1", s, o) == "OK"
    assert s["a"] == 2
    assert process_command("STOCK a", s, o) == "2 0"
    assert process_command("SHIP o1", s, o) == "ERR not reserved"
    assert process_command("SHIP zz", s, o) == "ERR unknown order"

    # Rule: CANCEL flow
    s, o = {"a": 5}, {}
    process_command("RESERVE o1 a 3", s, o)
    assert process_command("CANCEL o1", s, o) == "OK"
    assert process_command("STOCK a", s, o) == "5 0"
    assert process_command("CANCEL o1", s, o) == "ERR not reserved"
    assert process_command("CANCEL zz", s, o) == "ERR unknown order"

    # Rule: cancelled/shipped ids keep used status
    s, o = {"a": 10}, {}
    process_command("RESERVE o1 a 2", s, o)
    process_command("CANCEL o1", s, o)
    assert process_command("RESERVE o1 a 1", s, o) == "ERR order exists"
    process_command("RESERVE o2 a 2", s, o)
    process_command("SHIP o2", s, o)
    assert process_command("RESERVE o2 a 1", s, o) == "ERR order exists"

    # Rule: shipped order's qty no longer reserved
    s, o = {"a": 5}, {}
    process_command("RESERVE o1 a 3", s, o)
    process_command("SHIP o1", s, o)
    assert process_command("RESERVE o2 a 2", s, o) == "OK"

    # Rule: available recomputed after cancel
    s, o = {"a": 5}, {}
    process_command("RESERVE o1 a 3", s, o)
    process_command("CANCEL o1", s, o)
    assert process_command("RESERVE o2 a 5", s, o) == "OK"

    # End-to-end example
    lines = [
        "ADD a 5",
        "RESERVE o1 a 3",
        "STOCK a",
        "RESERVE o2 a 3",
        "SHIP o1",
        "STOCK a",
    ]
    assert run_lines(lines) == ["OK", "OK", "2 3", "ERR insufficient", "OK", "2 0"]


def main():
    out = []
    stock = {}
    orders = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        out.append(process_command(line, stock, orders))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
