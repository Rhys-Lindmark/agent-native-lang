import sys


def main() -> None:
    balances: dict[str, int] = {}
    out: list[str] = []

    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]

        if cmd == "OPEN":
            name = parts[1]
            if name in balances:
                out.append("ERR exists")
            else:
                balances[name] = 0
                out.append("OK")

        elif cmd == "DEPOSIT":
            name = parts[1]
            amt_str = parts[2]
            if name not in balances:
                out.append("ERR unknown")
            elif not amt_str.lstrip("-").isdigit() or int(amt_str) <= 0:
                out.append("ERR amount")
            else:
                balances[name] += int(amt_str)
                out.append("OK")

        elif cmd == "WITHDRAW":
            name = parts[1]
            amt_str = parts[2]
            if name not in balances:
                out.append("ERR unknown")
            elif not amt_str.lstrip("-").isdigit() or int(amt_str) <= 0:
                out.append("ERR amount")
            elif int(amt_str) > balances[name]:
                out.append("ERR insufficient")
            else:
                balances[name] -= int(amt_str)
                out.append("OK")

        elif cmd == "TRANSFER":
            src = parts[1]
            dst = parts[2]
            amt_str = parts[3]
            if src not in balances or dst not in balances:
                out.append("ERR unknown")
            elif src == dst:
                out.append("ERR self")
            elif not amt_str.lstrip("-").isdigit() or int(amt_str) <= 0:
                out.append("ERR amount")
            elif int(amt_str) > balances[src]:
                out.append("ERR insufficient")
            else:
                amt = int(amt_str)
                balances[src] -= amt
                balances[dst] += amt
                out.append("OK")

        elif cmd == "BALANCE":
            name = parts[1]
            if name not in balances:
                out.append("ERR unknown")
            else:
                out.append(str(balances[name]))

    total = sum(balances.values())
    out.append(f"TOTAL {total}")

    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
