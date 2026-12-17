import sys


class ParseError(Exception):
    pass


class Div0Error(Exception):
    pass


def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
        elif c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(('num', int(s[i:j])))
            i = j
        elif c in '+-*/%()':
            tokens.append((c, c))
            i += 1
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
        while True:
            tok = self.peek()
            if tok and tok[0] in ('+', '-'):
                self.advance()
                right = self.parse_term()
                node = (tok[0], node, right)
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            tok = self.peek()
            if tok and tok[0] in ('*', '/', '%'):
                self.advance()
                right = self.parse_unary()
                node = (tok[0], node, right)
            else:
                break
        return node

    def parse_unary(self):
        tok = self.peek()
        if tok and tok[0] == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise ParseError()
        if tok[0] == 'num':
            self.advance()
            return ('num', tok[1])
        if tok[0] == '(':
            self.advance()
            node = self.parse_expr()
            tok2 = self.peek()
            if tok2 is None or tok2[0] != ')':
                raise ParseError()
            self.advance()
            return node
        raise ParseError()

    def parse_full(self):
        node = self.parse_expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return node


def parse(s):
    tokens = tokenize(s)
    if not tokens:
        raise ParseError()
    return Parser(tokens).parse_full()


def trunc_div(a, b):
    if b == 0:
        raise Div0Error()
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def trunc_mod(a, b):
    if b == 0:
        raise Div0Error()
    q = trunc_div(a, b)
    return a - q * b


def eval_node(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -eval_node(node[1])
    op = kind
    a = eval_node(node[1])
    b = eval_node(node[2])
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
    raise AssertionError()


def evaluate_line(s):
    try:
        node = parse(s)
    except ParseError:
        return 'ERR parse'
    try:
        return eval_node(node)
    except Div0Error:
        return 'ERR div0'


def selftest():
    # Basic arithmetic and precedence
    assert evaluate_line('1+2*3') == 7
    assert evaluate_line('(1+2)*3') == 9
    assert evaluate_line('2-3-4') == -5
    assert evaluate_line('2-3*4') == -10
    assert evaluate_line('10/3') == 3
    assert evaluate_line('10%3') == 1

    # Truncation toward zero
    assert evaluate_line('-7/2') == -3
    assert evaluate_line('7/-2') == -3
    assert evaluate_line('-7/-2') == 3
    assert evaluate_line('7/2') == 3

    # Remainder sign of left operand
    assert evaluate_line('-7%3') == -1
    assert evaluate_line('7%-3') == 1
    assert evaluate_line('-7%-3') == -1
    # Identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = trunc_div(a, b)
            r = trunc_mod(a, b)
            assert q * b + r == a

    # Unary minus
    assert evaluate_line('-3') == -3
    assert evaluate_line('--3') == 3
    assert evaluate_line('---3') == -3
    assert evaluate_line('-(-3)') == 3
    assert evaluate_line('2*-3') == -6
    assert evaluate_line('2--3') == 5
    assert evaluate_line('-2+3') == 1

    # Spaces allowed
    assert evaluate_line('  1 +  2 * 3  ') == 7
    assert evaluate_line('( 1 + 2 ) * 3') == 9

    # Big integers
    big = '9' * 100
    assert evaluate_line(big + '+' + big) == 2 * int(big)
    assert evaluate_line(big + '*' + big) == int(big) * int(big)

    # Div by zero
    assert evaluate_line('1/0') == 'ERR div0'
    assert evaluate_line('1%0') == 'ERR div0'
    assert evaluate_line('1/(2-2)') == 'ERR div0'
    assert evaluate_line('0/0') == 'ERR div0'

    # Parse errors, including syntax checked before evaluation
    assert evaluate_line('1/0+') == 'ERR parse'
    assert evaluate_line('2*(3') == 'ERR parse'
    assert evaluate_line('') == 'ERR parse'
    assert evaluate_line('   ') == 'ERR parse'
    assert evaluate_line('1 2') == 'ERR parse'
    assert evaluate_line('()') == 'ERR parse'
    assert evaluate_line('(1') == 'ERR parse'
    assert evaluate_line('1)') == 'ERR parse'
    assert evaluate_line('+1') == 'ERR parse'
    assert evaluate_line('1+') == 'ERR parse'
    assert evaluate_line('1++2') == 'ERR parse'
    assert evaluate_line('a+1') == 'ERR parse'
    assert evaluate_line('1.5') == 'ERR parse'
    assert evaluate_line('1 @ 2') == 'ERR parse'
    assert evaluate_line('*1') == 'ERR parse'
    assert evaluate_line('(1+2))') == 'ERR parse'

    # Left associativity of equal precedence
    assert evaluate_line('10-2-3') == 5
    assert evaluate_line('100/10/2') == 5
    assert evaluate_line('100%30%7') == 3
    assert evaluate_line('2*3/4') == 1

    # Whitespace-only line is parse error (handled at top level as blank -> ignored)
    # Mixed
    assert evaluate_line('1 + 2 * ( 3 - 4 ) / 2') == 0
    assert evaluate_line('-(1+2)*3') == -9


def main():
    out = []
    for line in sys.stdin:
        s = line.rstrip('\n')
        if s.strip() == '':
            continue
        out.append(str(evaluate_line(s)))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == "__main__":
    main()
