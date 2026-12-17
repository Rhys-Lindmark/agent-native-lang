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

    def parse(self):
        self.skip_spaces()
        node = self.parse_expr()
        self.skip_spaces()
        if self.pos != self.n:
            raise ParseError
        return node

    def parse_expr(self):
        node = self.parse_term()
        while True:
            c = self.peek()
            if c == '+':
                self.pos += 1
                right = self.parse_term()
                node = ('+', node, right)
            elif c == '-':
                self.pos += 1
                right = self.parse_term()
                node = ('-', node, right)
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            c = self.peek()
            if c == '*':
                self.pos += 1
                right = self.parse_unary()
                node = ('*', node, right)
            elif c == '/':
                self.pos += 1
                right = self.parse_unary()
                node = ('/', node, right)
            elif c == '%':
                self.pos += 1
                right = self.parse_unary()
                node = ('%', node, right)
            else:
                break
        return node

    def parse_unary(self):
        c = self.peek()
        if c == '-':
            self.pos += 1
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        self.skip_spaces()
        if self.pos >= self.n:
            raise ParseError
        c = self.text[self.pos]
        if c == '(':
            self.pos += 1
            node = self.parse_expr()
            self.skip_spaces()
            if self.pos >= self.n or self.text[self.pos] != ')':
                raise ParseError
            self.pos += 1
            return node
        if c.isdigit() and c.isascii():
            start = self.pos
            while self.pos < self.n and self.text[self.pos].isdigit() and self.text[self.pos].isascii():
                self.pos += 1
            return ('num', int(self.text[start:self.pos]))
        raise ParseError


def eval_node(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -eval_node(node[1])
    left = eval_node(node[1])
    right = eval_node(node[2])
    if kind == '+':
        return left + right
    if kind == '-':
        return left - right
    if kind == '*':
        return left * right
    if kind == '/':
        if right == 0:
            raise DivZeroError
        # truncate toward zero
        q = abs(left) // abs(right)
        if (left < 0) != (right < 0):
            q = -q
        return q
    if kind == '%':
        if right == 0:
            raise DivZeroError
        q = eval_node(('/', node[1], node[2]))
        return left - q * right
    raise ParseError


def evaluate_line(line):
    try:
        node = Parser(line).parse()
    except ParseError:
        return 'ERR parse'
    try:
        return str(eval_node(node))
    except DivZeroError:
        return 'ERR div0'


def selftest():
    # basic arithmetic and precedence
    assert evaluate_line('1+2*3') == '7'
    assert evaluate_line('(1+2)*3') == '9'
    assert evaluate_line('2*(3') == 'ERR parse'
    assert evaluate_line('1/0') == 'ERR div0'
    # left associativity
    assert evaluate_line('1-2-3') == '-4'
    assert evaluate_line('8/2/2') == '2'
    assert evaluate_line('8%3%2') == '2'
    # unary minus
    assert evaluate_line('-7/2') == '-3'
    assert evaluate_line('7/-2') == '-3'
    assert evaluate_line('-7%3') == '-1'
    assert evaluate_line('7%-3') == '1'
    assert evaluate_line('--5') == '5'
    assert evaluate_line('-(-5)') == '5'
    assert evaluate_line('2*-3') == '-6'
    # division/remainder identity
    for a in (-7, -3, 0, 4, 9):
        for b in (-3, -2, 2, 3):
            val = int(evaluate_line(f'{a}/{b}'))
            rem = int(evaluate_line(f'{a}%{b}'))
            assert val * b + rem == a
    # spaces allowed
    assert evaluate_line(' 1 + 2 * 3 ') == '7'
    assert evaluate_line('( 1 + 2 ) * 3') == '9'
    # parse errors
    assert evaluate_line('') == 'ERR parse'
    assert evaluate_line('   ') == 'ERR parse'
    assert evaluate_line('1/0+') == 'ERR parse'
    assert evaluate_line('1+') == 'ERR parse'
    assert evaluate_line('*2') == 'ERR parse'
    assert evaluate_line('1 2') == 'ERR parse'
    assert evaluate_line('(1+2') == 'ERR parse'
    assert evaluate_line('1+2)') == 'ERR parse'
    assert evaluate_line('1..2') == 'ERR parse'
    assert evaluate_line('abc') == 'ERR parse'
    assert evaluate_line('1++2') == 'ERR parse'
    # div0 detection after full parse
    assert evaluate_line('1/(2-2)') == 'ERR div0'
    assert evaluate_line('1%(1-1)') == 'ERR div0'
    assert evaluate_line('1/0+') == 'ERR parse'
    # large integers
    assert evaluate_line('999999999999999999999999999999+1') == '1000000000000000000000000000000'


def main():
    out = []
    for line in sys.stdin:
        if line.strip() == '':
            continue
        out.append(evaluate_line(line.rstrip('\n')))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
