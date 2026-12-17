import sys

def selftest():
    # We'll test the core logic by simulating commands through a helper.
    def run(cmds):
        return process_lines(cmds)

    # Basic add and stock
    assert run(["ADD a 5", "STOCK a"]) == ["OK", "5 0"]
    # Reserve and available
    assert run(["ADD a 5", "RESERVE o1 a 3", "STOCK a"]) == ["OK", "OK", "2 3"]
    # Insufficient
    assert run(["ADD a 5", "RESERVE o1 a 3", "RESERVE o2 a 3"]) == ["OK", "OK", "ERR insufficient"]
    # Ship
    assert run(["ADD a 5", "RESERVE o1 a 3", "SHIP o1", "STOCK a"]) == ["OK", "OK", "OK", "2 0"]
    # Cancel returns units
    assert run(["ADD a 5", "RESERVE o1 a 3", "CANCEL o1", "STOCK a"]) == ["OK", "OK", "OK", "5 0"]
    # Order id reuse
    assert run(["ADD a 5", "RESERVE o1 a 1", "SHIP o1", "RESERVE o1 a 1"]) == ["OK", "OK", "OK", "ERR order exists"]
    # Bad qty formats
    for bad in ["0", "05", "+5", "-1", "1.0", "x"]:
        assert run([f"ADD a {bad}"]) == ["ERR qty"]
    # Order checks order: order exists before qty
    assert run(["ADD a 5", "RESERVE o1 a 1", "RESERVE o1 a 0"]) == ["OK", "OK", "ERR order exists"]
    # qty before unknown sku
    assert run(["RESERVE o1 z 0"]) == ["ERR qty"]
    # unknown sku
    assert run(["RESERVE o1 z 1"]) == ["ERR unknown sku"]
    # ship/cancel unknown order
    assert run(["SHIP x"]) == ["ERR unknown order"]
    assert run(["CANCEL x"]) == ["ERR unknown order"]
    # not reserved after ship/cancel
    assert run(["ADD a 5", "RESERVE o1 a 1", "SHIP o1", "SHIP o1"]) == ["OK", "OK", "OK", "ERR not reserved"]
    assert run(["ADD a 5", "RESERVE o1 a 1", "CANCEL o1", "CANCEL o1"]) == ["OK", "OK", "OK", "ERR not reserved"]
    # STOCK unknown sku
    assert run(["STOCK z"]) == ["ERR unknown sku"]
    # bad command / wrong tokens
    assert run(["ADD a"]) == ["ERR bad command"]
    assert run(["ADD a 5 6"]) == ["ERR bad command"]
    assert run(["FOO"]) == ["ERR bad command"]
    assert run(["STOCK"]) == ["ERR bad command"]
    # blank lines skipped
    assert run(["", "ADD a 1", ""]) == ["OK"]

def process_lines(lines):
    stock = {}       # sku -> total units added
    reserved = {}    # order -> (sku, qty)
    used_orders = set()
    out = []

    def is_pos_int(s):
        if not s:
            return False
        if s[0] == '0':
            return False
        return s.isdigit()

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]

        if cmd == "ADD":
            if len(parts) != 3:
                out.append("ERR bad command")
                continue
            sku, q = parts[1], parts[2]
            if not is_pos_int(q):
                out.append("ERR qty")
                continue
            stock[sku] = stock.get(sku, 0) + int(q)
            out.append("OK")

        elif cmd == "RESERVE":
            if len(parts) != 4:
                out.append("ERR bad command")
                continue
            order, sku, q = parts[1], parts[2], parts[3]
            if order in used_orders:
                out.append("ERR order exists")
                continue
            if not is_pos_int(q):
                out.append("ERR qty")
                continue
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            held = sum(v[1] for v in reserved.values() if v[0] == sku)
            avail = stock[sku] - held
            if int(q) > avail:
                out.append("ERR insufficient")
                continue
            reserved[order] = (sku, int(q))
            used_orders.add(order)
            out.append("OK")

        elif cmd == "SHIP":
            if len(parts) != 2:
                out.append("ERR bad command")
                continue
            order = parts[1]
            if order not in used_orders:
                out.append("ERR unknown order")
                continue
            if order not in reserved:
                out.append("ERR not reserved")
                continue
            sku, q = reserved.pop(order)
            stock[sku] -= q
            out.append("OK")

        elif cmd == "CANCEL":
            if len(parts) != 2:
                out.append("ERR bad command")
                continue
            order = parts[1]
            if order not in used_orders:
                out.append("ERR unknown order")
                continue
            if order not in reserved:
                out.append("ERR not reserved")
                continue
            reserved.pop(order)
            out.append("OK")

        elif cmd == "STOCK":
            if len(parts) != 2:
                out.append("ERR bad command")
                continue
            sku = parts[1]
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            held = sum(v[1] for v in reserved.values() if v[0] == sku)
            avail = stock[sku] - held
            out.append(f"{avail} {held}")

        else:
            out.append("ERR bad command")

    return out

def main():
    lines = sys.stdin.read().splitlines()
    for line in process_lines(lines):
        print(line)

if __name__ == "__main__":
    selftest()
    main()
