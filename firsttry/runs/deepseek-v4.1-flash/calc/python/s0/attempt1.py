import sys


class ParseError(Exception):
    pass


class DivZero(Exception):
    pass


def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
        elif c in '+-*/%()':
            tokens.append(c)
            i += 1
        elif c.isdigit() and c.isascii():
            j = i
            while j < n and s[j].isdigit() and s[j].isascii():
                j += 1
            tokens.append(('num', int(s[i:j])))
            i = j
        else:
            raise ParseError()
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self):
        node = self.expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return node

    def expr(self):
        node = self.term()
        while True:
            t = self.peek()
            if t == '+' or t == '-':
                self.advance()
                right = self.term()
                node = ('bin', t, node, right)
            else:
                break
        return node

    def term(self):
        node = self.unary()
        while True:
            t = self.peek()
            if t == '*' or t == '/' or t == '%':
                self.advance()
                right = self.unary()
                node = ('bin', t, node, right)
            else:
                break
        return node

    def unary(self):
        t = self.peek()
        if t == '-':
            self.advance()
            operand = self.unary()
            return ('neg', operand)
        return self.atom()

    def atom(self):
        t = self.peek()
        if t is None:
            raise ParseError()
        if isinstance(t, tuple) and t[0] == 'num':
            self.advance()
            return ('num', t[1])
        if t == '(':
            self.advance()
            node = self.expr()
            if self.peek() != ')':
                raise ParseError()
            self.advance()
            return node
        raise ParseError()


def ev(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -ev(node[1])
    # bin
    op = node[1]
    a = ev(node[2])
    b = ev(node[3])
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        if b == 0:
            raise DivZero()
        # truncate toward zero
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q
    if op == '%':
        if b == 0:
            raise DivZero()
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return a - q * b
    raise ParseError()


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        try:
            tokens = tokenize(line)
            parser = Parser(tokens)
            tree = parser.parse()
        except ParseError:
            out.append('ERR parse')
            continue
        try:
            val = ev(tree)
        except DivZero:
            out.append('ERR div0')
            continue
        out.append(str(val))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
