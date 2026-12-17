import sys

def is_valid_qty(q_str):
    # Q must be a positive integer without leading zero or sign
    if not q_str.isdigit():
        return False
    if q_str.startswith('0'):
        return False
    # Since it's digits and doesn't start with 0, it's >= 1
    return True

def solve():
    # stock[sku] = total units physically in warehouse
    stock = {}
    # reserved[sku] = units currently held for orders
    reserved = {}
    # orders[order_id] = {sku: qty}
    orders = {}
    # processed_orders = set of order_ids that have been shipped or cancelled
    processed_orders = set()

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
            sku, q_str = tokens[1], tokens[2]
            if not is_valid_qty(q_str):
                print("ERR qty")
                continue
            
            q = int(q_str)
            stock[sku] = stock.get(sku, 0) + q
            reserved[sku] = reserved.get(sku, 0)
            print("OK")

        elif cmd == "RESERVE":
            if len(tokens) != 4:
                print("ERR bad command")
                continue
            order_id, sku, q_str = tokens[1], tokens[2], tokens[3]
            
            if order_id in orders or order_id in processed_orders:
                print("ERR order exists")
                continue
            if not is_valid_qty(q_str):
                print("ERR qty")
                continue
            if sku not in stock:
                print("ERR unknown sku")
                continue
            
            q = int(q_str)
            available = stock[sku] - reserved[sku]
            if q > available:
                print("ERR insufficient")
                continue
            
            orders[order_id] = {sku: q}
            reserved[sku] = reserved.get(sku, 0) + q
            print("OK")

        elif cmd == "SHIP":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            order_id = tokens[1]
            
            if order_id not in orders and order_id not in processed_orders:
                print("ERR unknown order")
                continue
            if order_id in processed_orders:
                print("ERR not reserved")
                continue
            
            # Ship the order: remove from physical stock
            order_data = orders.pop(order_id)
            for sku, q in order_data.items():
                stock[sku] -= q
                reserved[sku] -= q
            processed_orders.add(order_id)
            print("OK")

        elif cmd == "CANCEL":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            order_id = tokens[1]
            
            if order_id not in orders and order_id not in processed_orders:
                print("ERR unknown order")
                continue
            if order_id in processed_orders:
                print("ERR not reserved")
                continue
            
            # Cancel the order: release the reservation
            order_data = orders.pop(order_id)
            for sku, q in order_data.items():
                reserved[sku] -= q
            processed_orders.add(order_id)
            print("OK")

        elif cmd == "STOCK":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            sku = tokens[1]
            if sku not in stock:
                print("ERR unknown sku")
                continue
            
            res = reserved.get(sku, 0)
            avail = stock[sku] - res
            print(f"{avail} {res}")

        else:
            print("ERR bad command")

if __name__ == "__main__":
    solve()
