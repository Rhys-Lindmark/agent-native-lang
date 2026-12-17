import sys

def main():
    # Data structures:
    # stock: dict sku -> total units added (int)
    # reserved_orders: dict order_id -> dict {sku: qty} for active reservations
    # order_status: dict order_id -> 'reserved' | 'shipped' | 'cancelled'
    # used_order_ids: set of order ids that have been used at all (to prevent reuse)
    
    stock = {}  # sku -> total quantity
    reserved_orders = {}  # order_id -> {sku: qty}
    order_status = {}  # order_id -> status string
    used_order_ids = set()
    
    # We also need to track per-sku how much is reserved across all active orders
    # reserved_per_sku: dict sku -> int (total reserved units for this sku)
    reserved_per_sku = {}
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        tokens = line.split()
        
        if len(tokens) == 0:
            print("ERR bad command")
            continue
        
        cmd = tokens[0]
        
        if cmd == "ADD":
            if len(tokens) != 3:
                print("ERR bad command")
                continue
            sku = tokens[1]
            q_str = tokens[2]
            
            # Validate Q: positive integer, no leading zero, no sign
            if not validate_positive_int(q_str):
                print("ERR qty")
                continue
            
            q = int(q_str)
            
            if sku not in stock:
                stock[sku] = 0
            stock[sku] += q
            print("OK")
        
        elif cmd == "RESERVE":
            if len(tokens) != 4:
                print("ERR bad command")
                continue
            order_id = tokens[1]
            sku = tokens[2]
            q_str = tokens[3]
            
            # Check order id already used
            if order_id in used_order_ids:
                print("ERR order exists")
                continue
            
            # Validate Q
            if not validate_positive_int(q_str):
                print("ERR qty")
                continue
            
            q = int(q_str)
            
            # Check sku exists (was ever added)
            if sku not in stock:
                print("ERR unknown sku")
                continue
            
            # Check sufficient available
            total_reserved_for_sku = reserved_per_sku.get(sku, 0)
            available = stock[sku] - total_reserved_for_sku
            if q > available:
                print("ERR insufficient")
                continue
            
            # All checks passed, reserve
            used_order_ids.add(order_id)
            order_status[order_id] = 'reserved'
            reserved_orders[order_id] = {sku: q}
            
            if sku not in reserved_per_sku:
                reserved_per_sku[sku] = 0
            reserved_per_sku[sku] += q
            
            print("OK")
        
        elif cmd == "SHIP":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            order_id = tokens[1]
            
            if order_id not in used_order_ids:
                print("ERR unknown order")
                continue
            
            if order_status.get(order_id) != 'reserved':
                print("ERR not reserved")
                continue
            
            # Ship the order: remove reservation, reduce stock
            res = reserved_orders[order_id]
            for sku, qty in res.items():
                # Remove from reserved_per_sku
                reserved_per_sku[sku] -= qty
                # Reduce actual stock
                stock[sku] -= qty
            
            order_status[order_id] = 'shipped'
            del reserved_orders[order_id]
            print("OK")
        
        elif cmd == "CANCEL":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            order_id = tokens[1]
            
            if order_id not in used_order_ids:
                print("ERR unknown order")
                continue
            
            if order_status.get(order_id) != 'reserved':
                print("ERR not reserved")
                continue
            
            # Cancel: just remove reservation, stock stays same
            res = reserved_orders[order_id]
            for sku, qty in res.items():
                reserved_per_sku[sku] -= qty
            
            order_status[order_id] = 'cancelled'
            del reserved_orders[order_id]
            print("OK")
        
        elif cmd == "STOCK":
            if len(tokens) != 2:
                print("ERR bad command")
                continue
            sku = tokens[1]
            
            if sku not in stock:
                print("ERR unknown sku")
                continue
            
            total_reserved = reserved_per_sku.get(sku, 0)
            available = stock[sku] - total_reserved
            print(f"{available} {total_reserved}")
        
        else:
            print("ERR bad command")


def validate_positive_int(s):
    """Check if s is a valid positive integer with no leading zeros and no sign."""
    if not s:
        return False
    
    # Must be all digits
    if not s.isdigit():
        return False
    
    # No leading zero unless it's just "0" but 0 is not positive
    if len(s) > 1 and s[0] == '0':
        return False
    
    # Value must be positive (>0), so "0" is invalid
    if int(s) <= 0:
        return False
    
    return True


if __name__ == "__main__":
    main()
