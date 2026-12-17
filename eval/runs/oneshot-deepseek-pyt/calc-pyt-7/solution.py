import sys


class ParseError(Exception):
    pass


class DivZeroError(Exception):
    pass


def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c in ' \t':
            i += 1
            continue
        if c in '+-*/%()':
            tokens.append(c)
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(s[i:j])
            i = j
            continue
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

    def next(self):
        t = self.peek()
        if t is None:
            raise ParseError()
        self.pos += 1
        return t

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.next()
            rhs = self.parse_term()
            node = ('bin', op, node, rhs)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.next()
            rhs = self.parse_unary()
            node = ('bin', op, node, rhs)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.next()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        t = self.peek()
        if t is None:
            raise ParseError()
        if t == '(':
            self.next()
            node = self.parse_expr()
            if self.peek() != ')':
                raise ParseError()
            self.next()
            return node
        if t.isdigit():
            self.next()
            return ('num', int(t))
        raise ParseError()

    def parse_full(self):
        node = self.parse_expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return node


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
    raise ParseError()


def process_line(line):
    try:
        tokens = tokenize(line)
        if not tokens:
            return None
        parser = Parser(tokens)
        ast = parser.parse_full()
    except ParseError:
        return 'ERR parse'
    try:
        return str(evaluate(ast))
    except DivZeroError:
        return 'ERR div0'


def selftest():
    # Basic arithmetic
    assert process_line('1+2*3') == '7'
    assert process_line('(1+2)*3') == '9'
    # Unary minus
    assert process_line('-7/2') == '-3'
    assert process_line('7/-2') == '-3'
    assert process_line('- -5') == '5'
    assert process_line('--5') == '5'
    assert process_line('---5') == '-5'
    # Modulo sign of left operand
    assert process_line('-7%3') == '-1'
    assert process_line('7%-3') == '1'
    assert process_line('-7%-3') == '-1'
    # Identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = process_line(f'{a}/{b}')
            r = process_line(f'{a}%{b}')
            assert int(q) * b + int(r) == a, (a, b, q, r)
    # Left associativity
    assert process_line('10-3-2') == '5'
    assert process_line('100/10/2') == '5'
    assert process_line('2-3+4') == '3'
    assert process_line('20%7%3') == '0'  # 20%7=6, 6%3=0
    # Spaces
    assert process_line('  1 +  2 * 3  ') == '7'
    assert process_line('( 1 + 2 ) * 3') == '9'
    # Blank line
    assert process_line('') is None
    assert process_line('   ') is None
    # Parse errors
    assert process_line('2*(3') == 'ERR parse'
    assert process_line('1/0+') == 'ERR parse'
    assert process_line('1+') == 'ERR parse'
    assert process_line('*3') == 'ERR parse'
    assert process_line('1 2') == 'ERR parse'
    assert process_line('()') == 'ERR parse'
    assert process_line('(1))') == 'ERR parse'
    assert process_line('1++2') == 'ERR parse'
    assert process_line('abc') == 'ERR parse'
    assert process_line('1.5') == 'ERR parse'
    # Div by zero
    assert process_line('1/0') == 'ERR div0'
    assert process_line('1%0') == 'ERR div0'
    assert process_line('5/(2-2)') == 'ERR div0'
    # Parse checked before div0
    assert process_line('1/0+') == 'ERR parse'
    assert process_line('1/0)') == 'ERR parse'
    # Big integers
    assert process_line('99999999999999999999*99999999999999999999') == str(99999999999999999999 * 99999999999999999999)
    # Nested
    assert process_line('-((1+2)*(3-4))') == '3'
    assert process_line('-(1+2)*3') == '-9'
    # Zero handling
    assert process_line('0/5') == '0'
    assert process_line('0%-5') == '0'


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        result = process_line(line)
        if result is not None:
            out.append(result)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
