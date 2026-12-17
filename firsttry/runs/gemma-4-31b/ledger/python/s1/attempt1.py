import sys

def solve():
    # Store account balances in a dictionary: {name: balance}
    accounts = {}
    
    # Read from stdin line by line
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split()
        if not parts:
            continue
            
        cmd = parts[0]
        
        try:
            if cmd == "OPEN":
                name = parts[1]
                if name in accounts:
                    print("ERR exists")
                else:
                    accounts[name] = 0
                    print("OK")
            
            elif cmd == "DEPOSIT":
                name = parts[1]
                amt_str = parts[2]
                if name not in accounts:
                    print("ERR unknown")
                else:
                    amt = int(amt_str)
                    if amt <= 0:
                        print("ERR amount")
                    else:
                        accounts[name] += amt
                        print("OK")
                        
            elif cmd == "WITHDRAW":
                name = parts[1]
                amt_str = parts[2]
                if name not in accounts:
                    print("ERR unknown")
                else:
                    amt = int(amt_str)
                    if amt <= 0:
                        print("ERR amount")
                    elif accounts[name] < amt:
                        print("ERR insufficient")
                    else:
                        accounts[name] -= amt
                        print("OK")
                        
            elif cmd == "TRANSFER":
                src = parts[1]
                dst = parts[2]
                amt_str = parts[3]
                if src not in accounts or dst not in accounts:
                    print("ERR unknown")
                elif src == dst:
                    print("ERR self")
                else:
                    amt = int(amt_str)
                    if amt <= 0:
                        print("ERR amount")
                    elif accounts[src] < amt:
                        print("ERR insufficient")
                    else:
                        accounts[src] -= amt
                        accounts[dst] += amt
                        print("OK")
                        
            elif cmd == "BALANCE":
                name = parts[1]
                if name not in accounts:
                    print("ERR unknown")
                else:
                    print(accounts[name])
                    
        except (IndexError, ValueError):
            # This handles cases where input might not strictly follow the 
            # expected format, though the task implies valid tokens.
            pass

    # Calculate the sum of all balances
    total = sum(accounts.values())
    print(f"TOTAL {total}")

if __name__ == "__main__":
    solve()
