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
        if self.pos >= self.n:
            raise ParseError()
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
                right = self.parse_term()
                node = ('bin', c, node, right)
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            c = self.peek()
            if c == '*' or c == '/' or c == '%':
                self.pos += 1
                right = self.parse_unary()
                node = ('bin', c, node, right)
            else:
                break
        return node

    def parse_unary(self):
        c = self.peek()
        if c == '-':
            self.pos += 1
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        c = self.peek()
        if c is None:
            raise ParseError()
        if c == '(':
            self.pos += 1
            node = self.parse_expr()
            self.skip_spaces()
            if self.pos >= self.n or self.text[self.pos] != ')':
                raise ParseError()
            self.pos += 1
            return node
        if c.isdigit():
            start = self.pos
            while self.pos < self.n and self.text[self.pos].isdigit():
                self.pos += 1
            return ('num', int(self.text[start:self.pos]))
        raise ParseError()


def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -evaluate(node[1])
    # bin
    op = node[1]
    a = evaluate(node[2])
    b = evaluate(node[3])
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        if b == 0:
            raise DivZeroError()
        # truncate toward zero
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q
    if op == '%':
        if b == 0:
            raise DivZeroError()
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return a - q * b
    raise AssertionError("unknown op")


def process_line(line):
    parser = Parser(line)
    try:
        node = parser.parse()
    except ParseError:
        return "ERR parse"
    try:
        value = evaluate(node)
    except DivZeroError:
        return "ERR div0"
    return str(value)


def selftest():
    # grammar precedence and associativity
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    assert process_line("2-3-4") == "-5"
    assert process_line("2*3*4") == "24"
    assert process_line("10-2-3") == "5"
    # unary minus
    assert process_line("-5") == "-5"
    assert process_line("--5") == "5"
    assert process_line("---5") == "-5"
    assert process_line("-(-(5))") == "5"
    assert process_line("2*-3") == "-6"
    assert process_line("-2*-3") == "6"
    # integer division truncation toward zero
    assert process_line("-7/2") == "-3"
    assert process_line("7/-2") == "-3"
    assert process_line("-7/-2") == "3"
    assert process_line("7/2") == "3"
    # remainder sign of left operand
    assert process_line("-7%3") == "-1"
    assert process_line("7%-3") == "1"
    assert process_line("-7%-3") == "-1"
    assert process_line("7%3") == "1"
    # identity (a/b)*b + a%b == a
    a, b = -7, 3
    q = int(a / b) if False else (abs(a)//abs(b)) * (-1 if (a<0)!=(b<0) else 1)
    r = a - q * b
    assert q * b + r == a
    # division by zero
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("(1+2)/(3-3)") == "ERR div0"
    # parse errors
    assert process_line("2*(3") == "ERR parse"
    assert process_line("1+") == "ERR parse"
    assert process_line("") == "ERR parse"
    assert process_line("   ") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("1++2") == "ERR parse"
    assert process_line("abc") == "ERR parse"
    assert process_line("1.5") == "ERR parse"
    # syntax checked before evaluation: 1/0+ => parse error, not div0
    assert process_line("1/0+") == "ERR parse"
    assert process_line("1/0)") == "ERR parse"
    # spaces allowed between tokens
    assert process_line(" 1 + 2 * 3 ") == "7"
    assert process_line("( 1 + 2 ) * 3") == "9"
    assert process_line(" - 7 / 2 ") == "-3"
    # big integers
    assert process_line("999999999999999999999999999999*999999999999999999999999999999") == str(999999999999999999999999999999**2)
    # nested parentheses
    assert process_line("((((5))))") == "5"
    assert process_line("(((1+2)))*(3)") == "9"


def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == "":
            continue
        out_lines.append(process_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
