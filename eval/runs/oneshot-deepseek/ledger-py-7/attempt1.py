import sys

def main():
    accounts = {}
    out = []

    for line in sys.stdin:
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
            amt = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
            elif not is_positive_int(amt):
                out.append("ERR amount")
            else:
                accounts[name] += int(amt)
                out.append("OK")
        elif cmd == "WITHDRAW":
            name = parts[1]
            amt = parts[2]
            if name not in accounts:
                out.append("ERR unknown")
            elif not is_positive_int(amt):
                out.append("ERR amount")
            elif int(amt) > accounts[name]:
                out.append("ERR insufficient")
            else:
                accounts[name] -= int(amt)
                out.append("OK")
        elif cmd == "TRANSFER":
            frm = parts[1]
            to = parts[2]
            amt = parts[3]
            if frm not in accounts or to not in accounts:
                out.append("ERR unknown")
            elif frm == to:
                out.append("ERR self")
            elif not is_positive_int(amt):
                out.append("ERR amount")
            elif int(amt) > accounts[frm]:
                out.append("ERR insufficient")
            else:
                accounts[frm] -= int(amt)
                accounts[to] += int(amt)
                out.append("OK")
        elif cmd == "BALANCE":
            name = parts[1]
            if name not in accounts:
                out.append("ERR unknown")
            else:
                out.append(str(accounts[name]))

    out.append("TOTAL " + str(sum(accounts.values())))
    sys.stdout.write("\n".join(out) + "\n")

def is_positive_int(s):
    try:
        v = int(s)
    except ValueError:
        return False
    return v > 0

main()
