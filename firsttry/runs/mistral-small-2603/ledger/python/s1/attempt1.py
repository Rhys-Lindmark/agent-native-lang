import sys

def main():
    accounts = {}
    outputs = []

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        cmd = parts[0]

        try:
            if cmd == "OPEN":
                if len(parts) != 2:
                    raise ValueError("ERR exists")
                name = parts[1]
                if name in accounts:
                    outputs.append("ERR exists")
                else:
                    accounts[name] = 0
                    outputs.append("OK")

            elif cmd == "DEPOSIT":
                if len(parts) != 3:
                    raise ValueError("ERR amount")
                name, amt_str = parts[1], parts[2]
                if name not in accounts:
                    outputs.append("ERR unknown")
                else:
                    try:
                        amt = int(amt_str)
                    except ValueError:
                        outputs.append("ERR amount")
                        continue
                    if amt <= 0:
                        outputs.append("ERR amount")
                    else:
                        accounts[name] += amt
                        outputs.append("OK")

            elif cmd == "WITHDRAW":
                if len(parts) != 3:
                    raise ValueError("ERR amount")
                name, amt_str = parts[1], parts[2]
                if name not in accounts:
                    outputs.append("ERR unknown")
                else:
                    try:
                        amt = int(amt_str)
                    except ValueError:
                        outputs.append("ERR amount")
                        continue
                    if amt <= 0:
                        outputs.append("ERR amount")
                    elif accounts[name] < amt:
                        outputs.append("ERR insufficient")
                    else:
                        accounts[name] -= amt
                        outputs.append("OK")

            elif cmd == "TRANSFER":
                if len(parts) != 4:
                    raise ValueError("ERR unknown")
                from_name, to_name, amt_str = parts[1], parts[2], parts[3]
                if from_name not in accounts or to_name not in accounts:
                    outputs.append("ERR unknown")
                elif from_name == to_name:
                    outputs.append("ERR self")
                else:
                    try:
                        amt = int(amt_str)
                    except ValueError:
                        outputs.append("ERR amount")
                        continue
                    if amt <= 0:
                        outputs.append("ERR amount")
                    elif accounts[from_name] < amt:
                        outputs.append("ERR insufficient")
                    else:
                        accounts[from_name] -= amt
                        accounts[to_name] += amt
                        outputs.append("OK")

            elif cmd == "BALANCE":
                if len(parts) != 2:
                    raise ValueError("ERR unknown")
                name = parts[1]
                if name not in accounts:
                    outputs.append("ERR unknown")
                else:
                    outputs.append(str(accounts[name]))

            else:
                raise ValueError("ERR unknown")

        except ValueError as e:
            outputs.append(str(e))

    total = sum(accounts.values())
    outputs.append(f"TOTAL {total}")

    print("\n".join(outputs))

if __name__ == "__main__":
    main()
