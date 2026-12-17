import sys

def main():
    accounts = {}  # name -> balance (int)
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split()
        cmd = parts[0]
        
        if cmd == "OPEN":
            if len(parts) < 2:
                print("ERR unknown")
                continue
            name = parts[1]
            if name in accounts:
                print("ERR exists")
                continue
            accounts[name] = 0
            print("OK")
        
        elif cmd == "DEPOSIT":
            if len(parts) < 3:
                print("ERR unknown")
                continue
            name = parts[1]
            amt_str = parts[2]
            
            # Check if account exists
            if name not in accounts:
                print("ERR unknown")
                continue
            
            # Parse amount
            try:
                amt = int(amt_str)
            except ValueError:
                print("ERR amount")
                continue
            
            if amt <= 0:
                print("ERR amount")
                continue
            
            accounts[name] += amt
            print("OK")
        
        elif cmd == "WITHDRAW":
            if len(parts) < 3:
                print("ERR unknown")
                continue
            name = parts[1]
            amt_str = parts[2]
            
            # Check if account exists
            if name not in accounts:
                print("ERR unknown")
                continue
            
            # Parse amount
            try:
                amt = int(amt_str)
            except ValueError:
                print("ERR amount")
                continue
            
            if amt <= 0:
                print("ERR amount")
                continue
            
            if accounts[name] < amt:
                print("ERR insufficient")
                continue
            
            accounts[name] -= amt
            print("OK")
        
        elif cmd == "TRANSFER":
            if len(parts) < 4:
                print("ERR unknown")
                continue
            from_name = parts[1]
            to_name = parts[2]
            amt_str = parts[3]
            
            # Check if both accounts exist
            if from_name not in accounts or to_name not in accounts:
                print("ERR unknown")
                continue
            
            # Check self transfer
            if from_name == to_name:
                print("ERR self")
                continue
            
            # Parse amount
            try:
                amt = int(amt_str)
            except ValueError:
                print("ERR amount")
                continue
            
            if amt <= 0:
                print("ERR amount")
                continue
            
            if accounts[from_name] < amt:
                print("ERR insufficient")
                continue
            
            accounts[from_name] -= amt
            accounts[to_name] += amt
            print("OK")
        
        elif cmd == "BALANCE":
            if len(parts) < 2:
                print("ERR unknown")
                continue
            name = parts[1]
            
            if name not in accounts:
                print("ERR unknown")
                continue
            
            print(accounts[name])
        
        else:
            # Unknown command - treat as error but what kind? 
            # The spec doesn't cover this, but we'll just skip or print nothing.
            # Based on typical problems, unknown commands might not appear.
            pass
    
    total = sum(accounts.values())
    print(f"TOTAL {total}")

if __name__ == "__main__":
    main()
