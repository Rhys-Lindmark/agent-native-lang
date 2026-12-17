import sys

def main():
    accounts = {}
    out = []
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        cmd = parts[0]
        if cmd == "OPEN":
            name = parts[1]
            if name in accounts:
                out.append("ERR exists")
            else:
                accounts[name] = 0
                out.append("OK")
        elif cmd == "DEPOSIT":
            name = parts[1]
            amt_str = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
                continue
            try:
                amt = int(amt_str)
            except ValueError:
                out.append("ERR amount")
                continue
            if amt <= 0:
                out.append("ERR amount")
                continue
            accounts[name] += amt
            out.append("OK")
        elif cmd == "WITHDRAW":
            name = parts[1]
            amt_str = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
                continue
            try:
                amt = int(amt_str)
            except ValueError:
                out.append("ERR amount")
                continue
            if amt <= 0:
                out.append("ERR amount")
                continue
            if amt > accounts[name]:
                out.append("ERR insufficient")
                continue
            accounts[name] -= amt
            out.append("OK")
        elif cmd == "TRANSFER":
            src = parts[1]
            dst = parts[2]
            amt_str = parts[3]
            if src not in accounts or dst not in accounts:
                out.append("ERR unknown")
                continue
            if src == dst:
                out.append("ERR self")
                continue
            try:
                amt = int(amt_str)
            except ValueError:
                out.append("ERR amount")
                continue
            if amt <= 0:
                out.append("ERR amount")
                continue
            if amt > accounts[src]:
                out.append("ERR insufficient")
                continue
            accounts[src] -= amt
            accounts[dst] += amt
            out.append("OK")
        elif cmd == "BALANCE":
            name = parts[1]
            if name not in accounts:
                out.append("ERR unknown")
            else:
                out.append(str(accounts[name]))
        else:
            out.append("ERR unknown")
    total = sum(accounts.values())
    out.append(f"TOTAL {total}")
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
