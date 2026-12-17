import sys

def is_valid_qty(q_str):
    """Check if Q is a positive integer without leading zeros or signs."""
    if not q_str:
        return False
    if q_str[0] == '0':
        return False
    if not q_str.isdigit():
        return False
    return True

def solve():
    # stock: {sku: total_units}
    stock = {}
    # reserved: {sku: total_reserved_units}
    reserved = {}
    # orders: {order_id: (sku, qty, status)} 
    # status: 'reserved', 'shipped', 'cancelled'
    orders = {}

    # Process stdin line by line
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        tokens = line.split()
        cmd = tokens[0]

        if cmd == 'ADD':
            if len(tokens) != 3:
                print("ERR bad command")
                continue
            sku, q_str = tokens[1], tokens[2]
            if not is_valid_qty(q_str):
                print("ERR qty")
                continue
            
            q = int(q_str)
            stock[sku] = stock.get(sku, 0) + q
            if sku not in reserved:
                reserved[sku] = 0
            print("OK")

        elif cmd == 'RESERVE':
            if len(tokens) != 4:
                print("ERR bad command")
                continue
            oid, sku, q_str = tokens[1], tokens[2], tokens[3]
            
            if oid in orders:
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
            
            reserved[sku] += q
            orders[oid] = (sku, q, 'reserved')
            print("OK")

        elif cmd == 'SHIP':
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            oid = tokens[1]
            
            if oid not in orders:
                print("ERR unknown order")
                continue
            
            sku, q, status = orders[oid]
            if status != 'reserved':
                print("ERR not reserved")
                continue
            
            # Remove from total stock and remove from reserved pool
            stock[sku] -= q
            reserved[sku] -= q
            orders[oid] = (sku, q, 'shipped')
            print("OK")

        elif cmd == 'CANCEL':
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            oid = tokens[1]
            
            if oid not in orders:
                print("ERR unknown order")
                continue
            
            sku, q, status = orders[oid]
            if status != 'reserved':
                print("ERR not reserved")
                continue
            
            # Just return the units to the available pool
            reserved[sku] -= q
            orders[oid] = (sku, q, 'cancelled')
            print("OK")

        elif cmd == 'STOCK':
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            sku = tokens[1]
            
            if sku not in stock:
                print("ERR unknown sku")
                continue
            
            available = stock[sku] - reserved[sku]
            res_units = reserved[sku]
            print(f"{available} {res_units}")

        else:
            print("ERR bad command")

if __name__ == "__main__":
    solve()
