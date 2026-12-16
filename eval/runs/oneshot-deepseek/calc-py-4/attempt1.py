import sys


class ParseError(Exception):
    pass


class DivZeroError(Exception):
    pass


def tokenize(line):
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c == ' ':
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

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.advance()
            right = self.parse_term()
            node = (op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.advance()
            right = self.parse_unary()
            node = (op, node, right)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise ParseError()
        if isinstance(tok, tuple) and tok[0] == 'num':
            self.advance()
            return ('num', tok[1])
        if tok == '(':
            self.advance()
            node = self.parse_expr()
            if self.peek() != ')':
                raise ParseError()
            self.advance()
            return node
        raise ParseError()


def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -evaluate(node[1])
    op = kind
    left = evaluate(node[1])
    right = evaluate(node[2])
    if op == '+':
        return left + right
    if op == '-':
        return left - right
    if op == '*':
        return left * right
    if op == '/':
        if right == 0:
            raise DivZeroError()
        # truncate toward zero
        q = abs(left) // abs(right)
        if (left < 0) != (right < 0):
            q = -q
        return q
    if op == '%':
        if right == 0:
            raise DivZeroError()
        q = abs(left) // abs(right)
        if (left < 0) != (right < 0):
            q = -q
        return left - q * right
    raise ParseError()


def process_line(line):
    try:
        tokens = tokenize(line)
        if not tokens:
            return None
        parser = Parser(tokens)
        ast = parser.parse_expr()
        if parser.pos != len(tokens):
            return 'ERR parse'
    except ParseError:
        return 'ERR parse'
    try:
        value = evaluate(ast)
    except DivZeroError:
        return 'ERR div0'
    return str(value)


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        result = process_line(line)
        if result is not None:
            out.append(result)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
