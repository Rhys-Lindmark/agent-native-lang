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
        value = self.parse_term()
        while True:
            c = self.peek()
            if c == '+':
                self.pos += 1
                rhs = self.parse_term()
                value = value + rhs
            elif c == '-':
                self.pos += 1
                rhs = self.parse_term()
                value = value - rhs
            else:
                break
        return value

    def parse_term(self):
        value = self.parse_unary()
        while True:
            c = self.peek()
            if c == '*':
                self.pos += 1
                rhs = self.parse_unary()
                value = value * rhs
            elif c == '/':
                self.pos += 1
                rhs = self.parse_unary()
                value = trunc_div(value, rhs)
            elif c == '%':
                self.pos += 1
                rhs = self.parse_unary()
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

    def parse_full(self):
        value = self.parse_expr()
        self.skip_spaces()
        if self.pos != self.n:
            raise ParseError()
        return value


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
    return a - trunc_div(a, b) * b


def evaluate_line(line):
    try:
        parser = Parser(line)
        value = parser.parse_full()
    except ParseError:
        return "ERR parse"
    except DivZeroError:
        return "ERR div0"
    return str(value)


def selftest():
    # Basic precedence
    assert evaluate_line("1+2*3") == "7"
    assert evaluate_line("(1+2)*3") == "9"
    # Left associativity
    assert evaluate_line("10-3-2") == "5"
    assert evaluate_line("100/10/2") == "5"
    assert evaluate_line("2*3*4") == "24"
    # Unary minus
    assert evaluate_line("-7/2") == "-3"
    assert evaluate_line("7/-2") == "-3"
    assert evaluate_line("-7/-2") == "3"
    assert evaluate_line("--5") == "5"
    assert evaluate_line("---5") == "-5"
    # Modulo sign follows left operand
    assert evaluate_line("-7%3") == "-1"
    assert evaluate_line("7%-3") == "1"
    assert evaluate_line("-7%-3") == "-1"
    # (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            assert trunc_div(a, b) * b + trunc_mod(a, b) == a
    # Spaces
    assert evaluate_line(" 1 + 2 * 3 ") == "7"
    assert evaluate_line("( 1 + 2 ) * 3") == "9"
    # Division by zero
    assert evaluate_line("1/0") == "ERR div0"
    assert evaluate_line("1%0") == "ERR div0"
    # Parse errors
    assert evaluate_line("2*(3") == "ERR parse"
    assert evaluate_line("1/0+") == "ERR parse"
    assert evaluate_line("") == "ERR parse"
    assert evaluate_line("   ") == "ERR parse"
    assert evaluate_line("1++2") == "ERR parse"
    assert evaluate_line("1 2") == "ERR parse"
    assert evaluate_line("(1+2))") == "ERR parse"
    assert evaluate_line("abc") == "ERR parse"
    assert evaluate_line("1+") == "ERR parse"
    # Big integers
    assert evaluate_line("99999999999999999999999999999999*99999999999999999999999999999999") == str(99999999999999999999999999999999 * 99999999999999999999999999999999)
    # Nested parens and unary
    assert evaluate_line("-(3+4)") == "-7"
    assert evaluate_line("-(3+4)*2") == "-14"
    # Truncation toward zero
    assert evaluate_line("-1/2") == "0"
    assert evaluate_line("1/-2") == "0"


def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == "":
            continue
        out_lines.append(evaluate_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
