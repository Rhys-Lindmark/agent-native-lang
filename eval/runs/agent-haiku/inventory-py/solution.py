import re
import sys

QTY_RE = re.compile(r"[1-9][0-9]*")


def valid_qty(s):
    return QTY_RE.fullmatch(s) is not None


def main():
    stock = {}      # sku -> total units in stock (ever added, minus shipped)
    held = {}       # sku -> units held by active reservations
    orders = {}     # order id -> [sku, qty, active]; ids are never reused
    out = []

    for raw in sys.stdin.read().split("\n"):
        tokens = raw.split()
        if not tokens:
            continue
        cmd = tokens[0]
        args = tokens[1:]

        if cmd == "ADD" and len(args) == 2:
            sku, q = args
            if not valid_qty(q):
                out.append("ERR qty")
            else:
                stock[sku] = stock.get(sku, 0) + int(q)
                out.append("OK")

        elif cmd == "RESERVE" and len(args) == 3:
            order, sku, q = args
            if order in orders:
                out.append("ERR order exists")
            elif not valid_qty(q):
                out.append("ERR qty")
            elif sku not in stock:
                out.append("ERR unknown sku")
            else:
                n = int(q)
                available = stock[sku] - held.get(sku, 0)
                if n > available:
                    out.append("ERR insufficient")
                else:
                    held[sku] = held.get(sku, 0) + n
                    orders[order] = [sku, n, True]
                    out.append("OK")

        elif cmd == "SHIP" and len(args) == 1:
            order = args[0]
            if order not in orders:
                out.append("ERR unknown order")
            else:
                sku, n, active = orders[order]
                if not active:
                    out.append("ERR not reserved")
                else:
                    stock[sku] -= n
                    held[sku] -= n
                    orders[order][2] = False
                    out.append("OK")

        elif cmd == "CANCEL" and len(args) == 1:
            order = args[0]
            if order not in orders:
                out.append("ERR unknown order")
            else:
                sku, n, active = orders[order]
                if not active:
                    out.append("ERR not reserved")
                else:
                    held[sku] -= n
                    orders[order][2] = False
                    out.append("OK")

        elif cmd == "STOCK" and len(args) == 1:
            sku = args[0]
            if sku not in stock:
                out.append("ERR unknown sku")
            else:
                r = held.get(sku, 0)
                out.append(f"{stock[sku] - r} {r}")

        else:
            out.append("ERR bad command")

    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
