import sys

def solve():
    # accounts maps account name to its current balance
    accounts = {}
    
    # Read all lines from stdin
    lines = sys.stdin.read().splitlines()
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split()
        cmd = parts[0]
        
        if cmd == "OPEN":
            name = parts[1]
            if name in accounts:
                print("ERR exists")
            else:
                accounts[name] = 0
                print("OK")
                
        elif cmd == "DEPOSIT":
            name = parts[1]
            try:
                amt = int(parts[2])
            except (ValueError, IndexError):
                # Although task implies AMT is an integer token, 
                # we handle potential parsing errors gracefully.
                print("ERR amount")
                continue
                
            if name not in accounts:
                print("ERR unknown")
            elif amt <= 0:
                print("ERR amount")
            else:
                accounts[name] += amt
                print("OK")
                
        elif cmd == "WITHDRAW":
            name = parts[1]
            try:
                amt = int(parts[2])
            except (ValueError, IndexError):
                print("ERR amount")
                continue
                
            if name not in accounts:
                print("ERR unknown")
            elif amt <= 0:
                print("ERR amount")
            elif accounts[name] < amt:
                print("ERR insufficient")
            else:
                accounts[name] -= amt
                print("OK")
                
        elif cmd == "TRANSFER":
            from_acc = parts[1]
            to_acc = parts[2]
            try:
                amt = int(parts[3])
            except (ValueError, IndexError):
                print("ERR amount")
                continue
                
            if from_acc not in accounts or to_acc not in accounts:
                print("ERR unknown")
            elif from_acc == to_acc:
                print("ERR self")
            elif amt <= 0:
                print("ERR amount")
            elif accounts[from_acc] < amt:
                print("ERR insufficient")
            else:
                accounts[from_acc] -= amt
                accounts[to_acc] += amt
                print("OK")
                
        elif cmd == "BALANCE":
            name = parts[1]
            if name not in accounts:
                print("ERR unknown")
            else:
                print(accounts[name])
        else:
            # Ignore unknown commands if any
            pass

    # Final total is the sum of all current balances
    total = sum(accounts.values())
    print(f"TOTAL {total}")

if __name__ == "__main__":
    solve()
