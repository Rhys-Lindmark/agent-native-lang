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
            continue
        if c.isdigit():
            j = i
            while j < n and line[j].isdigit():
                j += 1
            tokens.append(('num', int(line[i:j])))
            i = j
            continue
        if c in '+-*/%()':
            tokens.append((c, c))
            i += 1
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

    def parse(self):
        # Build an AST (or evaluate directly? We must check syntax fully before eval,
        # so build AST first).
        node = self.expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return node

    def expr(self):
        node = self.term()
        while True:
            t = self.peek()
            if t is not None and t[0] in ('+', '-'):
                op = self.advance()[0]
                right = self.term()
                node = ('bin', op, node, right)
            else:
                break
        return node

    def term(self):
        node = self.unary()
        while True:
            t = self.peek()
            if t is not None and t[0] in ('*', '/', '%'):
                op = self.advance()[0]
                right = self.unary()
                node = ('bin', op, node, right)
            else:
                break
        return node

    def unary(self):
        t = self.peek()
        if t is not None and t[0] == '-':
            self.advance()
            operand = self.unary()
            return ('neg', operand)
        return self.atom()

    def atom(self):
        t = self.peek()
        if t is None:
            raise ParseError()
        if t[0] == 'num':
            self.advance()
            return ('num', t[1])
        if t[0] == '(':
            self.advance()
            node = self.expr()
            t2 = self.peek()
            if t2 is None or t2[0] != ')':
                raise ParseError()
            self.advance()
            return node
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
    return a - trunc_div(a, b) * b


def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -evaluate(node[1])
    # bin
    op = node[1]
    left = evaluate(node[2])
    right = evaluate(node[3])
    if op == '+':
        return left + right
    if op == '-':
        return left - right
    if op == '*':
        return left * right
    if op == '/':
        return trunc_div(left, right)
    if op == '%':
        return trunc_mod(left, right)
    raise AssertionError("unknown op")


def process_line(line):
    stripped = line.strip()
    if stripped == '':
        return None
    try:
        tokens = tokenize(stripped)
        parser = Parser(tokens)
        ast = parser.parse()
    except ParseError:
        return "ERR parse"
    try:
        val = evaluate(ast)
    except DivZeroError:
        return "ERR div0"
    return str(val)


def selftest():
    # basic arithmetic
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    assert process_line("-7/2") == "-3"
    assert process_line("7/-2") == "-3"
    assert process_line("-7%3") == "-1"
    assert process_line("7%-3") == "1"
    assert process_line("1/0") == "ERR div0"
    assert process_line("2*(3") == "ERR parse"
    assert process_line("1/0+") == "ERR parse"
    # blank lines
    assert process_line("") is None
    assert process_line("   ") is None
    # spaces
    assert process_line(" 1 + 2 * 3 ") == "7"
    assert process_line("-(1+2)") == "-3"
    assert process_line("--5") == "5"
    assert process_line("---5") == "-5"
    # left associativity
    assert process_line("10-3-2") == "5"
    assert process_line("100/10/2") == "5"
    assert process_line("2-3+4") == "3"
    assert process_line("2*3%4") == "2"
    assert process_line("20/3%4") == "2"
    # mod sign
    assert process_line("-7/2*2 + -7%2") == "-7"
    assert process_line("7/-2*-2 + 7%-2") == "7"
    # truncation toward zero
    assert process_line("-7/2") == "-3"
    assert process_line("7/-2") == "-3"
    assert process_line("-1/2") == "0"
    assert process_line("1/-2") == "0"
    # div0 in mod
    assert process_line("5%0") == "ERR div0"
    # parse errors
    assert process_line("1+") == "ERR parse"
    assert process_line("+1") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("(1+)") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("1a") == "ERR parse"
    assert process_line("a") == "ERR parse"
    assert process_line("1++2") == "ERR parse"
    assert process_line("(1+2") == "ERR parse"
    assert process_line("1+2)") == "ERR parse"
    # whole-line syntax check before eval
    assert process_line("1/0+") == "ERR parse"
    assert process_line("1/0)") == "ERR parse"
    assert process_line("(1/0)+") == "ERR parse"
    # big integers
    big = "9" * 50
    assert process_line(big) == big
    assert process_line(f"{big}+1") == str(int(big) + 1)
    # nested unary
    assert process_line("-(-(-3))") == "-3"
    # combined
    assert process_line("2+3*4-5/2") == "12"
    # no eval if syntax error even with div0 inside
    assert process_line("(1/0") == "ERR parse"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        res = process_line(line)
        if res is not None:
            out.append(res)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
