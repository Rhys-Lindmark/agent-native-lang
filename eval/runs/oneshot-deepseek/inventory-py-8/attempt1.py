import sys


def is_valid_qty(token: str) -> bool:
    if not token or not token.isdigit():
        return False
    if token[0] == "0":
        return False
    return True


def main() -> None:
    stock = {}          # sku -> total units added
    reserved = {}       # order -> (sku, qty)
    used_orders = set() # all order ids ever used
    out = []

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        tokens = line.split()

        cmd = tokens[0]

        if cmd == "ADD":
            if len(tokens) != 3:
                out.append("ERR bad command")
                continue
            sku, qty_s = tokens[1], tokens[2]
            if not is_valid_qty(qty_s):
                out.append("ERR qty")
                continue
            qty = int(qty_s)
            stock[sku] = stock.get(sku, 0) + qty
            out.append("OK")

        elif cmd == "RESERVE":
            if len(tokens) != 4:
                out.append("ERR bad command")
                continue
            order, sku, qty_s = tokens[1], tokens[2], tokens[3]
            if order in used_orders:
                out.append("ERR order exists")
                continue
            if not is_valid_qty(qty_s):
                out.append("ERR qty")
                continue
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            qty = int(qty_s)
            held = sum(q for (s, q) in reserved.values() if s == sku)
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
            reserved.pop(order)
            out.append("OK")

        elif cmd == "STOCK":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            sku = tokens[1]
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            held = sum(q for (s, q) in reserved.values() if s == sku)
            available = stock[sku] - held
            out.append(f"{available} {held}")

        else:
            out.append("ERR bad command")

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
