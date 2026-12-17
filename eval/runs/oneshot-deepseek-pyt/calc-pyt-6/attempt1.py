import sys
import re


class ParseError(Exception):
    pass


class DivZeroError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def next(self):
        tok = self.peek()
        if tok is not None:
            self.pos += 1
        return tok

    def parse_expr(self):
        value = self.parse_term()
        while True:
            tok = self.peek()
            if tok == '+':
                self.next()
                rhs = self.parse_term()
                value = value + rhs
            elif tok == '-':
                self.next()
                rhs = self.parse_term()
                value = value - rhs
            else:
                break
        return value

    def parse_term(self):
        value = self.parse_unary()
        while True:
            tok = self.peek()
            if tok == '*':
                self.next()
                rhs = self.parse_unary()
                value = value * rhs
            elif tok == '/':
                self.next()
                rhs = self.parse_unary()
                if rhs == 0:
                    raise DivZeroError()
                # truncate toward zero
                q = abs(value) // abs(rhs)
                if (value < 0) ^ (rhs < 0):
                    q = -q
                value = q
            elif tok == '%':
                self.next()
                rhs = self.parse_unary()
                if rhs == 0:
                    raise DivZeroError()
                # remainder with sign of left operand
                q = abs(value) // abs(rhs)
                if (value < 0) ^ (rhs < 0):
                    q = -q
                value = value - q * rhs
            else:
                break
        return value

    def parse_unary(self):
        tok = self.peek()
        if tok == '-':
            self.next()
            return -self.parse_unary()
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise ParseError()
        if tok == '(':
            self.next()
            value = self.parse_expr()
            if self.peek() != ')':
                raise ParseError()
            self.next()
            return value
        if tok.isdigit():
            self.next()
            return int(tok)
        raise ParseError()


def tokenize(line):
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c in ' \t\r\n':
            i += 1
            continue
        if c in '+-*/%()':
            tokens.append(c)
            i += 1
        elif c.isdigit():
            j = i
            while j < n and line[j].isdigit():
                j += 1
            tokens.append(line[i:j])
            i = j
        else:
            raise ParseError()
    return tokens


def evaluate_line(line):
    tokens = tokenize(line)
    parser = Parser(tokens)
    value = parser.parse_expr()
    if parser.peek() is not None:
        raise ParseError()
    return value


def process_line(line):
    try:
        value = evaluate_line(line)
        return str(value)
    except ParseError:
        return "ERR parse"
    except DivZeroError:
        return "ERR div0"


def selftest():
    # basic arithmetic and precedence
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    assert process_line("2-3-4") == "-5"  # left assoc
    assert process_line("8/2/2") == "2"   # left assoc
    assert process_line("10%4%3") == "2"  # left assoc: (10%4)=2, 2%3=2
    # unary minus
    assert process_line("-5") == "-5"
    assert process_line("--5") == "5"
    assert process_line("---5") == "-5"
    assert process_line("-2*-3") == "6"
    assert process_line("-(2+3)") == "-5"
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
    for a in range(-10, 11):
        for b in (1, 2, 3, -1, -2, -3, 5, -5):
            q = process_line(f"{a}/{b}")
            r = process_line(f"{a}%{b}")
            assert int(q) * b + int(r) == a, (a, b, q, r)
    # spaces
    assert process_line("  1 + 2 * 3  ") == "7"
    assert process_line("( 1 + 2 ) * 3") == "9"
    # big integers
    big = "9" * 100
    assert process_line(f"{big}*{big}") == str(int(big) * int(big))
    # div by zero
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("5/(2-2)") == "ERR div0"
    # parse errors, whole-line syntax checked before evaluation
    assert process_line("1/0+") == "ERR parse"
    assert process_line("2*(3") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("") == "ERR parse"
    assert process_line("1+") == "ERR parse"
    assert process_line("(1+2") == "ERR parse"
    assert process_line("1+2)") == "ERR parse"
    assert process_line("abc") == "ERR parse"
    assert process_line("1..2") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("1*/2") == "ERR parse"
    # leading zeros are fine as decimal integer
    assert process_line("007") == "7"
    assert process_line("0") == "0"


def main():
    for line in sys.stdin:
        # strip trailing newline only for blank check
        stripped = line.rstrip('\r\n')
        if stripped.strip() == "":
            continue
        print(process_line(stripped))


if __name__ == "__main__":
    main()
