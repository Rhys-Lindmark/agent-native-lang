import sys

def main():
    accounts = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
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
                amt = int(parts[2])
                if name not in accounts:
                    print("ERR unknown")
                elif amt <= 0:
                    print("ERR amount")
                else:
                    accounts[name] += amt
                    print("OK")
            elif cmd == "WITHDRAW":
                name = parts[1]
                amt = int(parts[2])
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
                from_name = parts[1]
                to_name = parts[2]
                amt = int(parts[3])
                if from_name not in accounts or to_name not in accounts:
                    print("ERR unknown")
                elif from_name == to_name:
                    print("ERR self")
                elif amt <= 0:
                    print("ERR amount")
                elif accounts[from_name] < amt:
                    print("ERR insufficient")
                else:
                    accounts[from_name] -= amt
                    accounts[to_name] += amt
                    print("OK")
            elif cmd == "BALANCE":
                name = parts[1]
                if name not in accounts:
                    print("ERR unknown")
                else:
                    print(accounts[name])
            else:
                # Unknown command, ignore per problem statement (only specified commands exist)
                pass
        except (ValueError, IndexError):
            # If conversion to int fails or missing arguments, treat as invalid command
            # but problem states commands are correct tokens, so this mainly handles int conversion
            # Since we assume valid commands, this should not happen; but for safety:
            print("ERR amount")  # Most likely error for malformed line
    total = sum(accounts.values())
    print(f"TOTAL {total}")

if __name__ == "__main__":
    main()
