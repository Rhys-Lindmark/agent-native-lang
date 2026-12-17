import sys

def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c in ' \t':
            i += 1
        elif c in '+-*/%()':
            tokens.append(c)
            i += 1
        elif c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(s[i:j])
            i = j
        else:
            raise ValueError("bad char")
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.tokens[self.pos]
            self.pos += 1
            right = self.parse_term()
            node = (op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.tokens[self.pos]
            self.pos += 1
            right = self.parse_unary()
            node = (op, node, right)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.pos += 1
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        t = self.peek()
        if t is None:
            raise ValueError("unexpected end")
        if t == '(':
            self.pos += 1
            node = self.parse_expr()
            if self.peek() != ')':
                raise ValueError("expected )")
            self.pos += 1
            return node
        if t.isdigit():
            self.pos += 1
            return ('num', int(t))
        raise ValueError("unexpected token")


def parse(tokens):
    p = Parser(tokens)
    node = p.parse_expr()
    if p.pos != len(tokens):
        raise ValueError("trailing tokens")
    return node


def evaluate(node):
    tag = node[0]
    if tag == 'num':
        return node[1]
    if tag == 'neg':
        return -evaluate(node[1])
    op, left, right = node
    a = evaluate(left)
    b = evaluate(right)
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        if b == 0:
            raise ZeroDivisionError()
        # truncate toward zero
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q
    if op == '%':
        if b == 0:
            raise ZeroDivisionError()
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return a - q * b
    raise ValueError("bad op")


def process_line(line):
    try:
        tokens = tokenize(line)
        node = parse(tokens)
    except ValueError:
        return "ERR parse"
    try:
        return str(evaluate(node))
    except ZeroDivisionError:
        return "ERR div0"


def selftest():
    # grammar basics
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    assert process_line("-7/2") == "-3"
    assert process_line("7/-2") == "-3"
    assert process_line("-7%3") == "-1"
    assert process_line("7%-3") == "1"
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("2*(3") == "ERR parse"
    # whole-line syntax before evaluation
    assert process_line("1/0+") == "ERR parse"
    assert process_line("1/0)") == "ERR parse"
    # division identity
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = int(a / b)  # Python int() truncates toward zero for float; use exact below
            # exact truncation
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            assert q * b + r == a
            assert (r == 0) or ((r < 0) == (a < 0))
    # unary chains
    assert process_line("--5") == "5"
    assert process_line("---5") == "-5"
    assert process_line("-(-5)") == "5"
    # left associativity
    assert process_line("10-3-2") == "5"
    assert process_line("100/10/2") == "5"
    assert process_line("100%30%7") == "3"
    # spaces
    assert process_line("  1 +  2 * 3  ") == "7"
    # big integers
    assert process_line("123456789012345678901234567890*2") == "246913578024691357802469135780"
    # empty / invalid
    assert process_line("") == "ERR parse"
    assert process_line("   ") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("1+") == "ERR parse"
    assert process_line("*1") == "ERR parse"
    assert process_line("1++2") == "ERR parse"


if __name__ == "__main__":
    out = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        out.append(process_line(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")
