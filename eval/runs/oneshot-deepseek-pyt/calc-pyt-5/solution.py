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
        elif c in '+-*/%()':
            tokens.append(c)
            i += 1
        elif c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(s[i:j])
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
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.advance()
            rhs = self.parse_term()
            node = (op, node, rhs)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.advance()
            rhs = self.parse_unary()
            node = (op, node, rhs)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.advance()
            return ('neg', self.parse_unary())
        return self.parse_atom()

    def parse_atom(self):
        t = self.peek()
        if t is None:
            raise ParseError()
        if t == '(':
            self.advance()
            node = self.parse_expr()
            if self.peek() != ')':
                raise ParseError()
            self.advance()
            return node
        if t.isdigit():
            self.advance()
            return ('num', int(t))
        raise ParseError()


def parse(s):
    tokens = tokenize(s)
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
        q = trunc_div(a, b)
        return a - q * b
    raise ParseError()


def process_line(line):
    try:
        node = parse(line)
    except ParseError:
        return "ERR parse"
    try:
        return str(evaluate(node))
    except DivZeroError:
        return "ERR div0"


def selftest():
    # basic precedence
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    # left associativity
    assert process_line("1-2-3") == "-4"
    assert process_line("8/4/2") == "1"
    assert process_line("10%4%3") == "2"
    # unary
    assert process_line("-7/2") == "-3"
    assert process_line("7/-2") == "-3"
    assert process_line("-7%-3") == "-1"
    assert process_line("7%-3") == "1"
    assert process_line("-7%3") == "-1"
    assert process_line("--5") == "5"
    assert process_line("-(-5)") == "5"
    assert process_line("---5") == "-5"
    # truncation toward zero
    assert process_line("7/2") == "3"
    assert process_line("-7/2") == "-3"
    # div0
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("1/(2-2)") == "ERR div0"
    # parse errors
    assert process_line("2*(3") == "ERR parse"
    assert process_line("1/0+") == "ERR parse"
    assert process_line("") == "ERR parse"
    assert process_line("1+") == "ERR parse"
    assert process_line(")") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("abc") == "ERR parse"
    assert process_line("1++2") == "ERR parse"
    # spaces
    assert process_line(" 1 + 2 * 3 ") == "7"
    assert process_line("( 1 + 2 ) * 3") == "9"
    # big integers
    assert process_line("999999999999999999999999999999+1") == "1000000000000000000000000000000"
    # modulo identity: (a/b)*b + a%b == a, with truncation toward zero
    a, b = -7, 3
    q = trunc_div(a, b)
    r = a - q * b
    assert q == -2
    assert r == -1
    assert process_line("-7%3") == str(r)


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
