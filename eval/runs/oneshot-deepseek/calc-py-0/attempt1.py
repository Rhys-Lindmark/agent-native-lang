import sys


def tokenize(line):
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c.isspace():
            i += 1
        elif c in '+-*/%()':
            tokens.append(c)
            i += 1
        elif c.isdigit():
            j = i
            while j < n and line[j].isdigit():
                j += 1
            tokens.append(('num', int(line[i:j])))
            i = j
        else:
            return None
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

    def parse_expr(self):
        # returns AST node
        node = self.parse_term()
        while True:
            tok = self.peek()
            if tok in ('+', '-'):
                self.advance()
                right = self.parse_term()
                node = ('bin', tok, node, right)
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            tok = self.peek()
            if tok in ('*', '/', '%'):
                self.advance()
                right = self.parse_unary()
                node = ('bin', tok, node, right)
            else:
                break
        return node

    def parse_unary(self):
        tok = self.peek()
        if tok == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise SyntaxError
        if tok == '(':
            self.advance()
            node = self.parse_expr()
            if self.peek() != ')':
                raise SyntaxError
            self.advance()
            return node
        if isinstance(tok, tuple) and tok[0] == 'num':
            self.advance()
            return ('num', tok[1])
        raise SyntaxError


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
            raise ZeroDivisionError
        # truncate toward zero
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q
    if op == '%':
        if b == 0:
            raise ZeroDivisionError
        q = evaluate(('bin', '/', ('num', a), ('num', b)))
        return a - q * b
    raise AssertionError


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        tokens = tokenize(line)
        if tokens is None:
            out.append('ERR parse')
            continue
        if not tokens:
            out.append('ERR parse')
            continue
        parser = Parser(tokens)
        try:
            ast = parser.parse_expr()
            if parser.pos != len(tokens):
                raise SyntaxError
        except SyntaxError:
            out.append('ERR parse')
            continue
        try:
            result = evaluate(ast)
        except ZeroDivisionError:
            out.append('ERR div0')
            continue
        out.append(str(result))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
