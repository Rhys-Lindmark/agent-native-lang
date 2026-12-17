import sys

def parse_qty(tok):
    if not tok:
        return None
    if tok[0] == '0':
        return None
    if not tok.isdigit():
        return None
    val = int(tok)
    if val <= 0:
        return None
    return val

def main():
    stock = {}
    reserved_total = {}
    order_state = {}   # order -> "reserved"/"shipped"/"cancelled"
    order_sku = {}
    order_qty = {}

    out = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        tokens = line.split()
        cmd = tokens[0]

        if cmd == "ADD":
            if len(tokens) != 3:
                out.append("ERR bad command")
                continue
            sku = tokens[1]
            q = parse_qty(tokens[2])
            if q is None:
                out.append("ERR qty")
                continue
            stock[sku] = stock.get(sku, 0) + q
            out.append("OK")
        elif cmd == "RESERVE":
            if len(tokens) != 4:
                out.append("ERR bad command")
                continue
            order = tokens[1]
            sku = tokens[2]
            q = parse_qty(tokens[3])
            if order in order_state:
                out.append("ERR order exists")
                continue
            if q is None:
                out.append("ERR qty")
                continue
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            available = stock[sku] - reserved_total.get(sku, 0)
            if q > available:
                out.append("ERR insufficient")
                continue
            reserved_total[sku] = reserved_total.get(sku, 0) + q
            order_state[order] = "reserved"
            order_sku[order] = sku
            order_qty[order] = q
            out.append("OK")
        elif cmd == "SHIP":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            order = tokens[1]
            if order not in order_state:
                out.append("ERR unknown order")
                continue
            if order_state[order] != "reserved":
                out.append("ERR not reserved")
                continue
            sku = order_sku[order]
            q = order_qty[order]
            stock[sku] -= q
            reserved_total[sku] -= q
            order_state[order] = "shipped"
            out.append("OK")
        elif cmd == "CANCEL":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            order = tokens[1]
            if order not in order_state:
                out.append("ERR unknown order")
                continue
            if order_state[order] != "reserved":
                out.append("ERR not reserved")
                continue
            sku = order_sku[order]
            q = order_qty[order]
            reserved_total[sku] -= q
            order_state[order] = "cancelled"
            out.append("OK")
        elif cmd == "STOCK":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            sku = tokens[1]
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            held = reserved_total.get(sku, 0)
            out.append(f"{stock[sku] - held} {held}")
        else:
            out.append("ERR bad command")

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
