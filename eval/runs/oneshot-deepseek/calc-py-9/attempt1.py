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

    def parse(self):
        self.skip_spaces()
        if self.pos >= self.n:
            raise ParseError()
        result = self.parse_expr()
        self.skip_spaces()
        if self.pos != self.n:
            raise ParseError()
        return result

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
                if rhs == 0:
                    raise DivZero()
                value = trunc_div(value, rhs)
            elif c == '%':
                self.pos += 1
                rhs = self.parse_unary()
                if rhs == 0:
                    raise DivZero()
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
            c2 = self.peek()
            if c2 != ')':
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


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        try:
            p = Parser(line)
            val = p.parse()
            out.append(str(val))
        except ParseError:
            out.append('ERR parse')
        except DivZero:
            out.append('ERR div0')
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
