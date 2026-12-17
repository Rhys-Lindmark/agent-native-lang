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
        value = self.parse_expr()
        self.skip_spaces()
        if self.pos != self.n:
            raise ParseError()
        return value

    def parse_expr(self):
        value = self.parse_term()
        while True:
            c = self.peek()
            if c == '+':
                self.pos += 1
                value = value + self.parse_term()
            elif c == '-':
                self.pos += 1
                value = value - self.parse_term()
            else:
                break
        return value

    def parse_term(self):
        value = self.parse_unary()
        while True:
            c = self.peek()
            if c == '*':
                self.pos += 1
                value = value * self.parse_unary()
            elif c == '/':
                self.pos += 1
                rhs = self.parse_unary()
                if rhs == 0:
                    raise DivZeroError()
                value = trunc_div(value, rhs)
            elif c == '%':
                self.pos += 1
                rhs = self.parse_unary()
                if rhs == 0:
                    raise DivZeroError()
                value = trunc_mod(value, rhs)
            else:
                break
        return value

    def parse_unary(self):
        c = self.peek()
        if c == '-':
            self.pos += 1
            return -self.parse_unary()
        return self.parse_atom()

    def parse_atom(self):
        c = self.peek()
        if c is None:
            raise ParseError()
        if c == '(':
            self.pos += 1
            value = self.parse_expr()
            if self.peek() != ')':
                raise ParseError()
            self.pos += 1
            return value
        if c.isdigit():
            start = self.pos
            while self.pos < self.n and self.text[self.pos].isdigit():
                self.pos += 1
            return int(self.text[start:self.pos])
        raise ParseError()


def trunc_div(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def trunc_mod(a, b):
    return a - trunc_div(a, b) * b


def evaluate(line):
    parser = Parser(line)
    try:
        return parser.parse()
    except ParseError:
        return "ERR parse"


def process_line(line):
    try:
        value = Parser(line).parse()
        return str(value)
    except ParseError:
        return "ERR parse"
    except DivZeroError:
        return "ERR div0"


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
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("5/(2-2)") == "ERR div0"
    # syntax checked before evaluation
    assert process_line("1/0+") == "ERR parse"
    assert process_line("(1/0") == "ERR parse"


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
