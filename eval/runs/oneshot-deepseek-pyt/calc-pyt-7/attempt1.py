import sys


# ---------- Lexer ----------

def tokenize(s):
    """Return list of tokens or None if invalid characters / empty."""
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
            tokens.append(s[i:j])
            i = j
            continue
        return None
    return tokens


# ---------- Parser (recursive descent) ----------

class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        t = self.peek()
        self.pos += 1
        return t

    def parse(self):
        node = self.expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return node

    def expr(self):
        node = self.term()
        while self.peek() in ('+', '-'):
            op = self.advance()
            right = self.term()
            node = (op, node, right)
        return node

    def term(self):
        node = self.unary()
        while self.peek() in ('*', '/', '%'):
            op = self.advance()
            right = self.unary()
            node = (op, node, right)
        return node

    def unary(self):
        if self.peek() == '-':
            self.advance()
            return ('neg', self.unary())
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


# ---------- Evaluator ----------

class DivZero(Exception):
    pass


def trunc_div(a, b):
    """Integer division truncating toward zero."""
    if b == 0:
        raise DivZero()
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def trunc_mod(a, b):
    """Remainder with sign of left operand."""
    if b == 0:
        raise DivZero()
    return a - trunc_div(a, b) * b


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
        return trunc_div(left, right)
    if op == '%':
        return trunc_mod(left, right)
    raise AssertionError("unknown op")


# ---------- Top-level per-line processing ----------

def process_line(line):
    tokens = tokenize(line)
    if tokens is None or len(tokens) == 0:
        return "ERR parse"
    try:
        node = Parser(tokens).parse()
    except ParseError:
        return "ERR parse"
    try:
        return str(evaluate(node))
    except DivZero:
        return "ERR div0"


# ---------- Self-test ----------

def selftest():
    # Basic precedence and left-associativity
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    assert process_line("2-3-4") == "-5"
    assert process_line("8/2/2") == "2"
    assert process_line("10-2-3") == "5"
    assert process_line("2*3+4") == "10"
    assert process_line("2+3*4") == "14"

    # Unary minus
    assert process_line("-5") == "-5"
    assert process_line("--5") == "5"
    assert process_line("---5") == "-5"
    assert process_line("-2*3") == "-6"
    assert process_line("2*-3") == "-6"
    assert process_line("-(1+2)") == "-3"

    # Spaces
    assert process_line("  1 +  2 * 3  ") == "7"
    assert process_line("( 1 + 2 ) * 3") == "9"

    # Truncating division
    assert process_line("-7/2") == "-3"
    assert process_line("7/-2") == "-3"
    assert process_line("-7/-2") == "3"
    assert process_line("7/2") == "3"

    # Modulo sign of left operand
    assert process_line("-7%3") == "-1"
    assert process_line("7%-3") == "1"
    assert process_line("-7%-3") == "-1"
    assert process_line("7%3") == "1"

    # Identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = trunc_div(a, b)
            r = trunc_mod(a, b)
            assert q * b + r == a, (a, b)

    # Division by zero
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("1/(2-2)") == "ERR div0"

    # Syntax errors
    assert process_line("2*(3") == "ERR parse"
    assert process_line("1/0+") == "ERR parse"
    assert process_line("") == "ERR parse"
    assert process_line("   ") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("+1") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("1+") == "ERR parse"
    assert process_line("(1)") == "1"
    assert process_line("((((5))))") == "5"
    assert process_line("1a") == "ERR parse"
    assert process_line("1.5") == "ERR parse"
    assert process_line(")") == "ERR parse"

    # Big integers
    big = "9" * 50
    assert process_line(big) == big
    assert process_line("100000000000000000000*100000000000000000000") == \
        "10000000000000000000000000000000000000000"

    # Non-negative decimal integers only in atom (so leading '-' handled by unary)
    assert process_line("-0") == "0"
    assert process_line("007") == "7"

    # Whole-line syntax checked before evaluation: 1/0+ must be parse error
    assert process_line("1/0+") == "ERR parse"


# ---------- Main ----------

if __name__ == "__main__":
    selftest()
    out = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        out.append(process_line(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")
