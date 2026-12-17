import sys

def main():
    # stock: sku -> total units added
    # reserved: order_id -> (sku, qty)
    # available = stock[sku] - sum of qty for all orders reserving that sku
    
    stock = {}  # sku -> total quantity
    reserved_orders = {}  # order_id -> (sku, qty)
    order_status = {}  # order_id -> 'reserved', 'shipped', 'cancelled'
    
    # We need to track which skus are reserved and by how much per sku
    # Let's maintain a dict: sku -> total reserved qty
    reserved_per_sku = {}  # sku -> total qty held by reserved orders
    
    def get_available(sku):
        if sku not in stock:
            return None
        total = stock.get(sku, 0)
        held = reserved_per_sku.get(sku, 0)
        return total - held
    
    def is_valid_positive_int(s):
        """Check if s is a positive integer without leading zeros or sign."""
        if not s:
            return False
        # Must be all digits
        if not s.isdigit():
            return False
        # No leading zero unless it's just "0", but 0 is not positive
        if len(s) > 1 and s[0] == '0':
            return False
        val = int(s)
        if val <= 0:
            return False
        return True
    
    lines = sys.stdin.read().splitlines()
    
    for line in lines:
        # Skip blank lines
        if not line.strip():
            continue
        
        tokens = line.split()
        
        if not tokens:
            continue
        
        cmd = tokens[0]
        
        if cmd == 'ADD':
            # ADD sku Q
            if len(tokens) != 3:
                print('ERR bad command')
                continue
            
            sku = tokens[1]
            q_str = tokens[2]
            
            if not is_valid_positive_int(q_str):
                print('ERR qty')
                continue
            
            q = int(q_str)
            
            if sku not in stock:
                stock[sku] = 0
            stock[sku] += q
            # Ensure reserved_per_sku has an entry for this sku (default 0)
            if sku not in reserved_per_sku:
                reserved_per_sku[sku] = 0
            
            print('OK')
        
        elif cmd == 'RESERVE':
            # RESERVE order sku Q
            if len(tokens) != 4:
                print('ERR bad command')
                continue
            
            order_id = tokens[1]
            sku = tokens[2]
            q_str = tokens[3]
            
            # Check order exists first
            if order_id in order_status:
                print('ERR order exists')
                continue
            
            # Check qty validity
            if not is_valid_positive_int(q_str):
                print('ERR qty')
                continue
            
            q = int(q_str)
            
            # Check unknown sku
            if sku not in stock:
                print('ERR unknown sku')
                continue
            
            # Check insufficient
            avail = get_available(sku)
            if avail is None or avail < q:
                print('ERR insufficient')
                continue
            
            # All good, reserve
            reserved_orders[order_id] = (sku, q)
            order_status[order_id] = 'reserved'
            if sku not in reserved_per_sku:
                reserved_per_sku[sku] = 0
            reserved_per_sku[sku] += q
            
            print('OK')
        
        elif cmd == 'SHIP':
            # SHIP order
            if len(tokens) != 2:
                print('ERR bad command')
                continue
            
            order_id = tokens[1]
            
            if order_id not in order_status:
                print('ERR unknown order')
                continue
            
            if order_status[order_id] != 'reserved':
                print('ERR not reserved')
                continue
            
            sku, q = reserved_orders[order_id]
            # Units leave stock: reduce stock, reduce reserved
            stock[sku] -= q
            reserved_per_sku[sku] -= q
            del reserved_orders[order_id]
            order_status[order_id] = 'shipped'
            
            print('OK')
        
        elif cmd == 'CANCEL':
            # CANCEL order
            if len(tokens) != 2:
                print('ERR bad command')
                continue
            
            order_id = tokens[1]
            
            if order_id not in order_status:
                print('ERR unknown order')
                continue
            
            if order_status[order_id] != 'reserved':
                print('ERR not reserved')
                continue
            
            sku, q = reserved_orders[order_id]
            # Units become available again: reduce reserved, stock stays same
            reserved_per_sku[sku] -= q
            del reserved_orders[order_id]
            order_status[order_id] = 'cancelled'
            
            print('OK')
        
        elif cmd == 'STOCK':
            # STOCK sku
            if len(tokens) != 2:
                print('ERR bad command')
                continue
            
            sku = tokens[1]
            
            if sku not in stock:
                print('ERR unknown sku')
                continue
            
            total = stock[sku]
            held = reserved_per_sku.get(sku, 0)
            avail = total - held
            
            print(f'{avail} {held}')
        
        else:
            print('ERR bad command')

if __name__ == '__main__':
    main()
