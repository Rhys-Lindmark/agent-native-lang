import sys


def is_valid_qty(s: str) -> bool:
    if not s:
        return False
    if s[0] == '0':
        return False
    if not s.isdigit():
        return False
    return True


def solve(lines):
    stock = {}          # sku -> total units added (ever available pool)
    reserved = {}       # order -> (sku, qty)
    used_orders = set() # order ids that have ever existed
    out = []

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        tokens = line.split()
        cmd = tokens[0]

        if cmd == "ADD":
            if len(tokens) != 3:
                out.append("ERR bad command")
                continue
            sku, q = tokens[1], tokens[2]
            if not is_valid_qty(q):
                out.append("ERR qty")
                continue
            stock[sku] = stock.get(sku, 0) + int(q)
            out.append("OK")

        elif cmd == "RESERVE":
            if len(tokens) != 4:
                out.append("ERR bad command")
                continue
            order, sku, q = tokens[1], tokens[2], tokens[3]
            if order in used_orders:
                out.append("ERR order exists")
                continue
            if not is_valid_qty(q):
                out.append("ERR qty")
                continue
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            qty = int(q)
            held = sum(v[1] for v in reserved.values() if v[0] == sku)
            available = stock[sku] - held
            if qty > available:
                out.append("ERR insufficient")
                continue
            reserved[order] = (sku, qty)
            used_orders.add(order)
            out.append("OK")

        elif cmd == "SHIP":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            order = tokens[1]
            if order not in used_orders:
                out.append("ERR unknown order")
                continue
            if order not in reserved:
                out.append("ERR not reserved")
                continue
            sku, qty = reserved.pop(order)
            stock[sku] -= qty
            out.append("OK")

        elif cmd == "CANCEL":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            order = tokens[1]
            if order not in used_orders:
                out.append("ERR unknown order")
                continue
            if order not in reserved:
                out.append("ERR not reserved")
                continue
            del reserved[order]
            out.append("OK")

        elif cmd == "STOCK":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            sku = tokens[1]
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            held = sum(v[1] for v in reserved.values() if v[0] == sku)
            available = stock[sku] - held
            out.append(f"{available} {held}")

        else:
            out.append("ERR bad command")

    return out


def selftest():
    # Basic example
    res = solve([
        "ADD a 5",
        "RESERVE o1 a 3",
        "STOCK a",
        "RESERVE o2 a 3",
        "SHIP o1",
        "STOCK a",
    ])
    assert res == ["OK", "OK", "2 3", "ERR insufficient", "OK", "2 0"], res

    # Blank lines skipped
    assert solve(["", "   ", "ADD x 1", ""]) == ["OK"]

    # Bad command
    assert solve(["FOO"]) == ["ERR bad command"]
    assert solve(["ADD a"]) == ["ERR bad command"]
    assert solve(["ADD a 1 2"]) == ["ERR bad command"]
    assert solve(["STOCK"]) == ["ERR bad command"]
    assert solve(["SHIP o1 extra"]) == ["ERR bad command"]

    # Qty validation
    assert solve(["ADD a 0"]) == ["ERR qty"]
    assert solve(["ADD a 05"]) == ["ERR qty"]
    assert solve(["ADD a +5"]) == ["ERR qty"]
    assert solve(["ADD a -1"]) == ["ERR qty"]
    assert solve(["ADD a abc"]) == ["ERR qty"]
    assert solve(["ADD a 10"]) == ["OK"]

    # RESERVE error ordering: order exists before qty before sku before insufficient
    r = solve([
        "ADD a 5",
        "RESERVE o1 a 3",
        "RESERVE o1 a 0",       # order exists (before qty)
        "RESERVE o2 zz 0",      # qty (before unknown sku)
        "RESERVE o3 zz 1",      # unknown sku
        "RESERVE o4 a 3",       # insufficient (only 2 available)
    ])
    assert r == ["OK", "OK", "ERR order exists", "ERR qty", "ERR unknown sku", "ERR insufficient"], r

    # SHIP / CANCEL
    r = solve([
        "SHIP nope",
        "CANCEL nope",
        "ADD a 5",
        "RESERVE o1 a 2",
        "SHIP o1",
        "SHIP o1",       # not reserved
        "CANCEL o1",     # not reserved
        "RESERVE o1 a 1",# order exists
    ])
    assert r == ["ERR unknown order", "ERR unknown order", "OK", "OK", "OK",
                 "ERR not reserved", "ERR not reserved", "ERR order exists"], r

    # CANCEL returns availability
    r = solve([
        "ADD a 5",
        "RESERVE o1 a 5",
        "STOCK a",
        "CANCEL o1",
        "STOCK a",
        "RESERVE o2 a 5",
        "STOCK a",
    ])
    assert r == ["OK", "OK", "0 5", "OK", "5 0", "OK", "0 5"], r

    # STOCK unknown sku
    assert solve(["STOCK zz"]) == ["ERR unknown sku"]

    # Multiple skus independent
    r = solve([
        "ADD a 3",
        "ADD b 4",
        "RESERVE o1 a 3",
        "RESERVE o2 b 2",
        "STOCK a",
        "STOCK b",
        "SHIP o1",
        "STOCK a",
        "STOCK b",
    ])
    assert r == ["OK", "OK", "OK", "OK", "0 3", "2 2", "OK", "0 0", "2 2"], r


def main():
    data = sys.stdin.read().splitlines()
    out = solve(data)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
