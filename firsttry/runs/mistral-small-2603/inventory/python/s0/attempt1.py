import sys

def main():
    stock = {}
    reserved = {}  # order -> {sku: qty}
    shipped = set()  # orders that have been shipped
    cancelled = set()  # orders that have been cancelled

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
            if not qty_str.isdigit() or qty_str.startswith('0') and len(qty_str) > 1:
                print("ERR qty")
                continue
            try:
                qty = int(qty_str)
            except ValueError:
                print("ERR qty")
                continue
            if qty <= 0:
                print("ERR qty")
                continue
            stock[sku] = stock.get(sku, 0) + qty
            print("OK")

        elif cmd == "RESERVE":
            if len(tokens) != 4:
                print("ERR bad command")
                continue
            order, sku, qty_str = tokens[1], tokens[2], tokens[3]
            if order in reserved or order in shipped or order in cancelled:
                print("ERR order exists")
                continue
            if not qty_str.isdigit() or qty_str.startswith('0') and len(qty_str) > 1:
                print("ERR qty")
                continue
            try:
                qty = int(qty_str)
            except ValueError:
                print("ERR qty")
                continue
            if qty <= 0:
                print("ERR qty")
                continue
            if sku not in stock:
                print("ERR unknown sku")
                continue
            available = stock[sku]
            if qty > available:
                print("ERR insufficient")
                continue
            stock[sku] = available - qty
            if order not in reserved:
                reserved[order] = {}
            reserved[order][sku] = qty
            print("OK")

        elif cmd == "SHIP":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            order = tokens[1]
            if order not in reserved:
                print("ERR unknown order")
                continue
            if order in shipped or order in cancelled:
                print("ERR not reserved")
                continue
            # Move reserved quantities back to stock? No, ship removes them
            # Remove the reservation
            for sku, qty in reserved[order].items():
                stock[sku] -= qty
            shipped.add(order)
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
            if order in shipped or order in cancelled:
                print("ERR not reserved")
                continue
            # Make quantities available again
            for sku, qty in reserved[order].items():
                stock[sku] += qty
            cancelled.add(order)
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
            reserved_qty = 0
            for order_res in reserved.values():
                if sku in order_res:
                    reserved_qty += order_res[sku]
            available = stock[sku] - reserved_qty
            print(f"{available} {reserved_qty}")

        else:
            print("ERR bad command")

if __name__ == "__main__":
    main()
