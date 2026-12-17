import sys


class ParseError(Exception):
    pass


class DivZeroError(Exception):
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
            c2 = self.peek()
            if c2 != ')':
                raise ParseError()
            self.pos += 1
            return node
        if c.isdigit():
            start = self.pos
            while self.pos < self.n and self.text[self.pos].isdigit():
                self.pos += 1
            return ('num', int(self.text[start:self.pos]))
        raise ParseError()


def trunc_div(a, b):
    if b == 0:
        raise DivZeroError()
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def trunc_mod(a, b):
    if b == 0:
        raise DivZeroError()
    q = trunc_div(a, b)
    return a - q * b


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
        return trunc_div(a, b)
    if kind == '%':
        return trunc_mod(a, b)
    raise AssertionError("bad node")


def parse_line(line):
    p = Parser(line)
    node = p.parse_expr()
    p.skip_spaces()
    if p.pos != p.n:
        raise ParseError()
    return node


def evaluate_line(line):
    node = parse_line(line)
    return eval_node(node)


def process_line(line):
    try:
        node = parse_line(line)
    except ParseError:
        return "ERR parse"
    try:
        return str(eval_node(node))
    except DivZeroError:
        return "ERR div0"


def selftest():
    # Basic precedence
    assert evaluate_line("1+2*3") == 7
    assert evaluate_line("(1+2)*3") == 9
    # Left associativity
    assert evaluate_line("10-3-2") == 5
    assert evaluate_line("100/10/5") == 2
    assert evaluate_line("2*3*4") == 24
    # Unary minus
    assert evaluate_line("-5") == -5
    assert evaluate_line("--5") == 5
    assert evaluate_line("---5") == -5
    assert evaluate_line("-(-5)") == 5
    assert evaluate_line("2*-3") == -6
    assert evaluate_line("-2*-3") == 6
    # Truncated division toward zero
    assert trunc_div(-7, 2) == -3
    assert trunc_div(7, -2) == -3
    assert trunc_div(-7, -2) == 3
    assert trunc_div(7, 2) == 3
    assert evaluate_line("-7/2") == -3
    assert evaluate_line("7/-2") == -3
    # Remainder sign of left operand
    assert trunc_mod(-7, 3) == -1
    assert trunc_mod(7, -3) == 1
    assert trunc_mod(-7, -3) == -1
    assert evaluate_line("-7%3") == -1
    assert evaluate_line("7%-3") == 1
    # Identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b != 0:
                assert trunc_div(a, b) * b + trunc_mod(a, b) == a
    # Spaces
    assert evaluate_line("  1 + 2 * 3  ") == 7
    assert evaluate_line("( 1 + 2 ) * 3") == 9
    # Big integers
    big = 10 ** 50
    assert evaluate_line(str(big) + "+1") == big + 1
    assert evaluate_line(str(big) + "*" + str(big)) == big * big
    # Parse errors
    assert process_line("2*(3") == "ERR parse"
    assert process_line("1/0+") == "ERR parse"
    assert process_line("1+") == "ERR parse"
    assert process_line("") == "ERR parse"
    assert process_line("   ") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("1++2") == "ERR parse"
    # Div0
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("5/(3-3)") == "ERR div0"
    assert process_line("-1/0") == "ERR div0"
    # Parse takes priority over div0
    assert process_line("1/0+") == "ERR parse"
    assert process_line("(1/0") == "ERR parse"
    # Combined
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    assert process_line("-7/2") == "-3"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
