import sys


def main():
    accounts = {}
    out = []
    data = sys.stdin.read().splitlines()
    for line in data:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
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
            amt_token = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
                continue
            try:
                amt = int(amt_token)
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
            amt_token = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
                continue
            try:
                amt = int(amt_token)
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
            frm = parts[1]
            to = parts[2]
            amt_token = parts[3]
            if frm not in accounts or to not in accounts:
                out.append("ERR unknown")
                continue
            if frm == to:
                out.append("ERR self")
                continue
            try:
                amt = int(amt_token)
            except ValueError:
                out.append("ERR amount")
                continue
            if amt <= 0:
                out.append("ERR amount")
                continue
            if amt > accounts[frm]:
                out.append("ERR insufficient")
                continue
            accounts[frm] -= amt
            accounts[to] += amt
            out.append("OK")

        elif cmd == "BALANCE":
            name = parts[1]
            if name not in accounts:
                out.append("ERR unknown")
            else:
                out.append(str(accounts[name]))

    total = sum(accounts.values())
    out.append(f"TOTAL {total}")
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
