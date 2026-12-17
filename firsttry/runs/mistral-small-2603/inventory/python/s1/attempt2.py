import sys

def main():
    stock = {}
    reserved = {}
    shipped_or_cancelled = set()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        tokens = line.split()
        cmd = tokens[0]

        if cmd == "ADD":
            if len(tokens) != 3:
                print("ERR bad command")
                continue
            sku, qty_str = tokens[1], tokens[2]
            if not qty_str.isdigit() or qty_str.startswith('0') or qty_str == '0':
                print("ERR qty")
                continue
            qty = int(qty_str)
            stock[sku] = stock.get(sku, 0) + qty
            print("OK")

        elif cmd == "RESERVE":
            if len(tokens) != 4:
                print("ERR bad command")
                continue
            order, sku, qty_str = tokens[1], tokens[2], tokens[3]
            if order in shipped_or_cancelled or order in reserved:
                print("ERR order exists")
                continue
            if not qty_str.isdigit() or qty_str.startswith('0') or qty_str == '0':
                print("ERR qty")
                continue
            qty = int(qty_str)
            if sku not in stock:
                print("ERR unknown sku")
                continue
            available = stock[sku] - reserved.get(sku, 0)
            if qty > available:
                print("ERR insufficient")
                continue
            reserved[sku] = reserved.get(sku, 0) + qty
            reserved[order] = (sku, qty)
            print("OK")

        elif cmd == "SHIP":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            order = tokens[1]
            if order not in reserved:
                print("ERR unknown order")
                continue
            if order in shipped_or_cancelled:
                print("ERR not reserved")
                continue
            shipped_or_cancelled.add(order)
            sku, qty = reserved[order]
            stock[sku] -= qty
            reserved[sku] -= qty
            if reserved[sku] == 0:
                del reserved[sku]
            del reserved[order]
            print("OK")

        elif cmd == "CANCEL":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            order = tokens[1]
            if order not in reserved:
                print("ERR unknown order")
                continue
            if order in shipped_or_cancelled:
                print("ERR not reserved")
                continue
            shipped_or_cancelled.add(order)
            sku, qty = reserved[order]
            reserved[sku] -= qty
            if reserved[sku] == 0:
                del reserved[sku]
            del reserved[order]
            print("OK")

        elif cmd == "STOCK":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            sku = tokens[1]
            if sku not in stock:
                print("ERR unknown sku")
                continue
            reserved_for_sku = reserved.get(sku, 0)
            available = stock[sku] - reserved_for_sku
            print(f"{available} {reserved_for_sku}")

        else:
            print("ERR bad command")

if __name__ == "__main__":
    main()
