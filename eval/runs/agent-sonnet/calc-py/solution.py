import sys
import threading

sys.set_int_max_str_digits(0)
sys.setrecursionlimit(1000000)


class ParseError(Exception):
    pass


class DivZero(Exception):
    pass


def parse(s):
    pos = 0
    n = len(s)

    def skip():
        nonlocal pos
        while pos < n and s[pos] in " \t\r":
            pos += 1

    def expr():
        nonlocal pos
        node = term()
        while True:
            skip()
            if pos < n and s[pos] in "+-":
                op = s[pos]
                pos += 1
                node = (op, node, term())
            else:
                return node

    def term():
        nonlocal pos
        node = unary()
        while True:
            skip()
            if pos < n and s[pos] in "*/%":
                op = s[pos]
                pos += 1
                node = (op, node, unary())
            else:
                return node

    def unary():
        nonlocal pos
        skip()
        if pos < n and s[pos] == "-":
            pos += 1
            return ("neg", unary())
        return atom()

    def atom():
        nonlocal pos
        skip()
        if pos >= n:
            raise ParseError
        c = s[pos]
        if c == "(":
            pos += 1
            node = expr()
            skip()
            if pos < n and s[pos] == ")":
                pos += 1
                return node
            raise ParseError
        if "0" <= c <= "9":
            st = pos
            while pos < n and "0" <= s[pos] <= "9":
                pos += 1
            return ("num", int(s[st:pos]))
        raise ParseError

    node = expr()
    skip()
    if pos != n:
        raise ParseError
    return node


def ev(node):
    k = node[0]
    if k == "num":
        return node[1]
    if k == "neg":
        return -ev(node[1])
    a = ev(node[1])
    b = ev(node[2])
    if k == "+":
        return a + b
    if k == "-":
        return a - b
    if k == "*":
        return a * b
    if b == 0:
        raise DivZero
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    if k == "/":
        return q
    return a - q * b


def main():
    out = []
    for line in sys.stdin.read().split("\n"):
        if line.strip(" \t\r") == "":
            continue
        try:
            out.append(str(ev(parse(line))))
        except ParseError:
            out.append("ERR parse")
        except DivZero:
            out.append("ERR div0")
    sys.stdout.write("".join(o + "\n" for o in out))


threading.stack_size(512 * 1024 * 1024)
t = threading.Thread(target=main)
t.start()
t.join()
