import sys


class ParseError(Exception):
    pass


class DivZero(Exception):
    pass


class Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.n = len(text)

    def skip_spaces(self):
        while self.pos < self.n and self.text[self.pos] == ' ':
            self.pos += 1

    def peek(self):
        self.skip_spaces()
        if self.pos < self.n:
            return self.text[self.pos]
        return None

    def parse_expr(self):
        node = self.parse_term()
        while True:
            c = self.peek()
            if c == '+':
                self.pos += 1
                node = ('+', node, self.parse_term())
            elif c == '-':
                self.pos += 1
                node = ('-', node, self.parse_term())
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            c = self.peek()
            if c == '*':
                self.pos += 1
                node = ('*', node, self.parse_unary())
            elif c == '/':
                self.pos += 1
                node = ('/', node, self.parse_unary())
            elif c == '%':
                self.pos += 1
                node = ('%', node, self.parse_unary())
            else:
                break
        return node

    def parse_unary(self):
        c = self.peek()
        if c == '-':
            self.pos += 1
            return ('neg', self.parse_unary())
        return self.parse_atom()

    def parse_atom(self):
        c = self.peek()
        if c is None:
            raise ParseError()
        if c == '(':
            self.pos += 1
            node = self.parse_expr()
            if self.peek() != ')':
                raise ParseError()
            self.pos += 1
            return node
        if c.isdigit():
            start = self.pos
            while self.pos < self.n and self.text[self.pos].isdigit():
                self.pos += 1
            return ('num', int(self.text[start:self.pos]))
        raise ParseError()

    def parse_full(self):
        node = self.parse_expr()
        self.skip_spaces()
        if self.pos != self.n:
            raise ParseError()
        return node


def trunc_div(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def trunc_mod(a, b):
    return a - trunc_div(a, b) * b


def eval_node(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -eval_node(node[1])
    a = eval_node(node[1])
    b = eval_node(node[2])
    if kind == '+':
        return a + b
    if kind == '-':
        return a - b
    if kind == '*':
        return a * b
    if kind == '/':
        if b == 0:
            raise DivZero()
        return trunc_div(a, b)
    if kind == '%':
        if b == 0:
            raise DivZero()
        return trunc_mod(a, b)
    raise AssertionError("bad node")


def evaluate(text):
    try:
        node = Parser(text).parse_full()
    except ParseError:
        return "ERR parse"
    try:
        return eval_node(node)
    except DivZero:
        return "ERR div0"


def selftest():
    # Basic arithmetic and precedence
    assert evaluate("1+2*3") == 7
    assert evaluate("(1+2)*3") == 9
    assert evaluate("2-3-4") == -5  # left assoc for -
    assert evaluate("2*3*4") == 24
    assert evaluate("100/10/2") == 5  # left assoc for /
    assert evaluate("10%7%3") == 0

    # Unary minus
    assert evaluate("-5") == -5
    assert evaluate("--5") == 5
    assert evaluate("---5") == -5
    assert evaluate("-(3+4)") == -7
    assert evaluate("-2*-3") == 6

    # Truncating division toward zero
    assert evaluate("-7/2") == -3
    assert evaluate("7/-2") == -3
    assert evaluate("-7/-2") == 3
    assert evaluate("7/2") == 3

    # Remainder with sign of left operand
    assert evaluate("-7%3") == -1
    assert evaluate("7%-3") == 1
    assert evaluate("-7%-3") == -1
    assert evaluate("7%3") == 1

    # Identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = trunc_div(a, b)
            r = trunc_mod(a, b)
            assert q * b + r == a

    # Spaces allowed between tokens
    assert evaluate(" 1 + 2 * 3 ") == 7
    assert evaluate("( 1 + 2 ) * 3") == 9
    assert evaluate("- 5") == -5

    # Division by zero
    assert evaluate("1/0") == "ERR div0"
    assert evaluate("1%0") == "ERR div0"
    assert evaluate("1/(2-2)") == "ERR div0"
    assert evaluate("1%(2-2)") == "ERR div0"

    # Parse errors - syntax checked before evaluation
    assert evaluate("1/0+") == "ERR parse"
    assert evaluate("2*(3") == "ERR parse"
    assert evaluate("") == "ERR parse"
    assert evaluate("   ") == "ERR parse"
    assert evaluate("1+") == "ERR parse"
    assert evaluate("+1") == "ERR parse"
    assert evaluate("1 2") == "ERR parse"
    assert evaluate("()") == "ERR parse"
    assert evaluate("1)") == "ERR parse"
    assert evaluate("(1") == "ERR parse"
    assert evaluate("a+1") == "ERR parse"
    assert evaluate("1..2") == "ERR parse"

    # Big integers
    big = "9" * 50
    assert evaluate(big) == int(big)
    assert evaluate(big + "*" + big) == int(big) * int(big)


def main():
    out = []
    for line in sys.stdin:
        stripped = line.strip()
        if stripped == "":
            continue
        result = evaluate(stripped)
        out.append(str(result))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
