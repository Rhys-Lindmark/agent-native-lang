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

    def parse(self):
        self.skip_spaces()
        node = self.parse_expr()
        self.skip_spaces()
        if self.pos != self.n:
            raise ParseError()
        return node

    def parse_expr(self):
        node = self.parse_term()
        while True:
            c = self.peek()
            if c == '+' or c == '-':
                self.pos += 1
                rhs = self.parse_term()
                node = ('bin', c, node, rhs)
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            c = self.peek()
            if c == '*' or c == '/' or c == '%':
                self.pos += 1
                rhs = self.parse_unary()
                node = ('bin', c, node, rhs)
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
    # bin
    _, op, left, right = node
    a = eval_node(left)
    b = eval_node(right)
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        if b == 0:
            raise DivZeroError()
        return trunc_div(a, b)
    if op == '%':
        if b == 0:
            raise DivZeroError()
        return trunc_mod(a, b)
    raise ParseError()


def evaluate(line):
    try:
        node = Parser(line).parse()
    except ParseError:
        return "ERR parse"
    try:
        return eval_node(node)
    except DivZeroError:
        return "ERR div0"


def process_line(line):
    result = evaluate(line)
    if isinstance(result, str):
        return result
    return str(result)


def selftest():
    # basic precedence
    assert evaluate("1+2*3") == 7
    assert evaluate("(1+2)*3") == 9
    # left associativity
    assert evaluate("10-3-2") == 5
    assert evaluate("100/10/2") == 5
    assert evaluate("2*3*4") == 24
    assert evaluate("10%7%3") == 0
    # unary minus
    assert evaluate("-5") == -5
    assert evaluate("--5") == 5
    assert evaluate("---5") == -5
    assert evaluate("-(-5)") == 5
    assert evaluate("-2*-3") == 6
    # division truncation toward zero
    assert evaluate("-7/2") == -3
    assert evaluate("7/-2") == -3
    assert evaluate("-7/-2") == 3
    assert evaluate("7/2") == 3
    # remainder with sign of left operand
    assert evaluate("-7%3") == -1
    assert evaluate("7%-3") == 1
    assert evaluate("-7%-3") == -1
    assert evaluate("7%3") == 1
    # identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            assert trunc_div(a, b) * b + trunc_mod(a, b) == a
    # spaces between tokens
    assert evaluate("1 + 2 * 3") == 7
    assert evaluate(" ( 1 + 2 ) * 3 ") == 9
    assert evaluate("- 7 / 2") == -3
    # big integers
    assert evaluate("99999999999999999999999999999999+1") == 10**32
    assert evaluate("2*1000000000000000000000") == 2 * 10**21
    # parse errors
    assert evaluate("2*(3") == "ERR parse"
    assert evaluate("1+2*3)") == "ERR parse"
    assert evaluate("") == "ERR parse"
    assert evaluate("1 2") == "ERR parse"
    assert evaluate("abc") == "ERR parse"
    assert evaluate("+5") == "ERR parse"
    assert evaluate("()") == "ERR parse"
    assert evaluate("1+") == "ERR parse"
    assert evaluate("1/0+") == "ERR parse"
    # div0 detection
    assert evaluate("1/0") == "ERR div0"
    assert evaluate("1%0") == "ERR div0"
    assert evaluate("5/(2-2)") == "ERR div0"
    # syntax checked before evaluation
    assert evaluate("1/0+") == "ERR parse"
    assert evaluate("(1/0") == "ERR parse"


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
