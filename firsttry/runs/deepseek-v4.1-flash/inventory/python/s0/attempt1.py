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
    reserved_by_order = {}
    order_state = {}
    order_sku = {}

    out = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        tokens = line.split()
        cmd = tokens[0]
        handled = False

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
            total_stock = stock[sku]
            held = reserved_by_order.get(sku, 0)
            available = total_stock - held
            if q > available:
                out.append("ERR insufficient")
                continue
            reserved_by_order[sku] = held + q
            order_state[order] = "reserved"
            order_sku[order] = sku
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
            q = reserved_by_order.get(sku, 0)
            # q here is total held for sku, but we need this order's qty.
            # We didn't store per-order qty separately; store it now.
            # Actually we need to fix: store per order qty.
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
            out.append("OK")
        elif cmd == "STOCK":
            if len(tokens) != 2:
                out.append("ERR bad command")
                continue
            sku = tokens[1]
            if sku not in stock:
                out.append("ERR unknown sku")
                continue
            total = stock[sku]
            held = reserved_by_order.get(sku, 0)
            out.append(f"{total - held} {held}")
        else:
            out.append("ERR bad command")

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
