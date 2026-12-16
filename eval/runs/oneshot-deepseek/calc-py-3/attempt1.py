import sys


class ParseError(Exception):
    pass


class DivZeroError(Exception):
    pass


class Parser:
    def __init__(self, text):
        self.tokens = self.tokenize(text)
        self.pos = 0

    @staticmethod
    def tokenize(text):
        tokens = []
        i = 0
        n = len(text)
        while i < n:
            c = text[i]
            if c in ' \t\r\n':
                i += 1
            elif c in '+-*/%()':
                tokens.append(c)
                i += 1
            elif c.isdigit():
                j = i
                while j < n and text[j].isdigit():
                    j += 1
                tokens.append(text[i:j])
                i = j
            else:
                raise ParseError()
        return tokens

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def next(self):
        tok = self.peek()
        if tok is None:
            raise ParseError()
        self.pos += 1
        return tok

    def parse(self):
        result = self.parse_expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return result

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.next()
            right = self.parse_term()
            node = ('bin', op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.next()
            right = self.parse_unary()
            node = ('bin', op, node, right)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.next()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise ParseError()
        if tok == '(':
            self.next()
            node = self.parse_expr()
            if self.peek() != ')':
                raise ParseError()
            self.next()
            return node
        if tok.isdigit():
            self.next()
            return ('num', int(tok))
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


def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -evaluate(node[1])
    _, op, left, right = node
    a = evaluate(left)
    b = evaluate(right)
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        return trunc_div(a, b)
    if op == '%':
        return trunc_mod(a, b)
    raise ParseError()


def main():
    out = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            parser = Parser(line)
            tree = parser.parse()
        except ParseError:
            out.append('ERR parse')
            continue
        try:
            value = evaluate(tree)
            out.append(str(value))
        except DivZeroError:
            out.append('ERR div0')
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
