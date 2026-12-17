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

    def parse(self):
        result = self.expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return result

    def expr(self):
        node = self.term()
        while self.peek() in ('+', '-'):
            op = self.advance()
            rhs = self.term()
            node = (op, node, rhs)
        return node

    def term(self):
        node = self.unary()
        while self.peek() in ('*', '/', '%'):
            op = self.advance()
            rhs = self.unary()
            node = (op, node, rhs)
        return node

    def unary(self):
        if self.peek() == '-':
            self.advance()
            operand = self.unary()
            return ('neg', operand)
        return self.atom()

    def atom(self):
        t = self.peek()
        if t is None:
            raise ParseError()
        if t == '(':
            self.advance()
            node = self.expr()
            if self.peek() != ')':
                raise ParseError()
            self.advance()
            return node
        if t.isdigit():
            self.advance()
            return ('num', int(t))
        raise ParseError()


def evaluate(node):
    tag = node[0]
    if tag == 'num':
        return node[1]
    if tag == 'neg':
        return -evaluate(node[1])
    op = tag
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


def solve_line(line):
    tokens = tokenize(line)
    if not tokens:
        return None
    parser = Parser(tokens)
    ast = parser.parse()
    return evaluate(ast)


def selftest():
    # basic precedence
    assert solve_line("1+2*3") == 7
    # parentheses
    assert solve_line("(1+2)*3") == 9
    # truncating division
    assert solve_line("-7/2") == -3
    assert solve_line("7/-2") == -3
    assert solve_line("-7/-2") == 3
    # remainder sign of left operand
    assert solve_line("-7%3") == -1
    assert solve_line("7%-3") == 1
    assert solve_line("-7%-3") == -1
    # identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = solve_line(f"{a}/{b}")
            r = solve_line(f"{a}%{b}")
            assert q * b + r == a
    # left associativity
    assert solve_line("10-3-2") == 5
    assert solve_line("100/10/5") == 2
    assert solve_line("2*3%4") == 2
    # unary chains
    assert solve_line("--5") == 5
    assert solve_line("---5") == -5
    assert solve_line("-(-3)") == 3
    # spaces allowed
    assert solve_line(" 1 + 2 * 3 ") == 7
    # big integers
    assert solve_line("123456789012345678901234567890*2") == 246913578024691357802469135780
    # parse errors
    for bad in ["", "2*(3", "1+", "1/0+", "()", "1 2", "abc", "(1+2", "1++2", "*3"]:
        try:
            solve_line(bad)
            ok = bad == ""
            assert ok, f"expected parse error for {bad!r}"
        except ParseError:
            pass
        except DivZeroError:
            assert False, f"expected parse error for {bad!r}, got div0"
    # div0
    for bad in ["1/0", "1%0", "1/(2-2)", "5/0+1"]:
        try:
            solve_line(bad)
            assert False, f"expected div0 for {bad!r}"
        except DivZeroError:
            pass
    # parse checked before evaluation
    try:
        solve_line("1/0+")
        assert False
    except ParseError:
        pass


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        try:
            result = solve_line(line)
        except ParseError:
            out.append("ERR parse")
            continue
        except DivZeroError:
            out.append("ERR div0")
            continue
        out.append(str(result))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    selftest()
    main()
