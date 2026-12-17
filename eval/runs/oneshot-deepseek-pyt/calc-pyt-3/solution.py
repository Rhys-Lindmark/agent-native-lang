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
        if c == ' ':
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
            tokens.append(('num', int(s[i:j])))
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

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_expr(self):
        node = self.parse_term()
        while True:
            tok = self.peek()
            if tok == '+' or tok == '-':
                self.advance()
                rhs = self.parse_term()
                node = (tok, node, rhs)
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            tok = self.peek()
            if tok == '*' or tok == '/' or tok == '%':
                self.advance()
                rhs = self.parse_unary()
                node = (tok, node, rhs)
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


def parse(s):
    tokens = tokenize(s)
    if not tokens:
        raise ParseError()
    p = Parser(tokens)
    node = p.parse_expr()
    if p.pos != len(tokens):
        raise ParseError()
    return node


def trunc_div(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def trunc_mod(a, b):
    return a - trunc_div(a, b) * b


def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -evaluate(node[1])
    op = kind
    a = evaluate(node[1])
    b = evaluate(node[2])
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        if b == 0:
            raise DivZeroError()
        return trunc_div(a, b)
    if op == '%':
        if b == 0:
            raise DivZeroError()
        return trunc_mod(a, b)
    raise ParseError()


def eval_line(line):
    try:
        node = parse(line)
    except ParseError:
        return 'ERR parse'
    try:
        return str(evaluate(node))
    except DivZeroError:
        return 'ERR div0'


def selftest():
    # Basic precedence
    assert eval_line('1+2*3') == '7'
    assert eval_line('(1+2)*3') == '9'
    # Left associativity
    assert eval_line('10-3-2') == '5'
    assert eval_line('100/10/2') == '5'
    assert eval_line('2*3*4') == '24'
    # Unary minus
    assert eval_line('-7/2') == '-3'
    assert eval_line('7/-2') == '-3'
    assert eval_line('-7/-2') == '3'
    assert eval_line('--5') == '5'
    assert eval_line('---5') == '-5'
    assert eval_line('-(-5)') == '5'
    # Modulo sign follows left operand, and division truncates toward zero
    assert eval_line('-7%3') == '-1'
    assert eval_line('7%-3') == '1'
    assert eval_line('-7%-3') == '-1'
    assert eval_line('7%3') == '1'
    # (a/b)*b + a%b == a
    for a in [-7, -1, 0, 1, 7]:
        for b in [-3, -2, 2, 3]:
            assert trunc_div(a, b) * b + trunc_mod(a, b) == a
    # Spaces allowed between tokens
    assert eval_line('  1 + 2 * 3  ') == '7'
    assert eval_line('( 1 + 2 ) * 3') == '9'
    # Syntax errors
    assert eval_line('2*(3') == 'ERR parse'
    assert eval_line('') == 'ERR parse'
    assert eval_line('   ') == 'ERR parse'
    assert eval_line('1+') == 'ERR parse'
    assert eval_line('*3') == 'ERR parse'
    assert eval_line('1 2') == 'ERR parse'
    assert eval_line('1++2') == 'ERR parse'
    assert eval_line('(1))') == 'ERR parse'
    assert eval_line('abc') == 'ERR parse'
    assert eval_line('1.5') == 'ERR parse'
    # Syntax check before evaluation: parse error wins over div0
    assert eval_line('1/0+') == 'ERR parse'
    assert eval_line('1/0)') == 'ERR parse'
    # Division by zero
    assert eval_line('1/0') == 'ERR div0'
    assert eval_line('1%0') == 'ERR div0'
    assert eval_line('5/(3-3)') == 'ERR div0'
    assert eval_line('5%(2-2)') == 'ERR div0'
    # Big integers
    big = 10 ** 50
    assert eval_line(str(big) + '*' + str(big)) == str(big * big)
    assert eval_line(str(big) + '/' + '7') == str(big // 7)
    # Negative divisor remainder consistency
    assert eval_line('-7%-2') == '-1'
    assert eval_line('7%2') == '1'


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(eval_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
