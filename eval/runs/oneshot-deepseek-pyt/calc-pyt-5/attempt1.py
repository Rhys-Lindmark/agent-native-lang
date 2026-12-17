import sys

# ---------- Tokenizer ----------

def tokenize(s):
    """Yield tokens as (kind, value). kind in {'num','op','(',')','end'}.
    Raises ValueError on invalid character."""
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            yield ('num', int(s[i:j]))
            i = j
            continue
        if c in '+-*/%()':
            if c == '(':
                yield ('(', '(')
            elif c == ')':
                yield (')', ')')
            else:
                yield ('op', c)
            i += 1
            continue
        raise ValueError(f"invalid char {c!r}")
    yield ('end', None)


# ---------- Parser (recursive descent) ----------

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_expr(self):
        # expr := term (('+'|'-') term)*
        node = self.parse_term()
        while True:
            kind, val = self.peek()
            if kind == 'op' and val in ('+', '-'):
                self.advance()
                rhs = self.parse_term()
                node = (val, node, rhs)
            else:
                break
        return node

    def parse_term(self):
        # term := unary (('*'|'/'|'%') unary)*
        node = self.parse_unary()
        while True:
            kind, val = self.peek()
            if kind == 'op' and val in ('*', '/', '%'):
                self.advance()
                rhs = self.parse_unary()
                node = (val, node, rhs)
            else:
                break
        return node

    def parse_unary(self):
        # unary := '-' unary | atom
        kind, val = self.peek()
        if kind == 'op' and val == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        kind, val = self.peek()
        if kind == 'num':
            self.advance()
            return ('num', val)
        if kind == '(':
            self.advance()
            node = self.parse_expr()
            kind2, val2 = self.peek()
            if kind2 != ')':
                raise ValueError("expected )")
            self.advance()
            return node
        raise ValueError("expected atom")

    def parse_full(self):
        node = self.parse_expr()
        kind, _ = self.peek()
        if kind != 'end':
            raise ValueError("trailing tokens")
        return node


def parse(s):
    """Parse a line; return AST or raise ValueError."""
    tokens = list(tokenize(s))
    p = Parser(tokens)
    return p.parse_full()


# ---------- Evaluator ----------

class DivZero(Exception):
    pass


def trunc_div(a, b):
    if b == 0:
        raise DivZero()
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def trunc_mod(a, b):
    if b == 0:
        raise DivZero()
    return a - trunc_div(a, b) * b


def evaluate(node):
    tag = node[0]
    if tag == 'num':
        return node[1]
    if tag == 'neg':
        return -evaluate(node[1])
    op = tag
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
    raise AssertionError(f"unknown op {op}")


def solve_line(line):
    try:
        ast = parse(line)
    except (ValueError, IndexError):
        return "ERR parse"
    try:
        return str(evaluate(ast))
    except DivZero:
        return "ERR div0"


# ---------- Self test ----------

def selftest():
    # Basic precedence
    assert solve_line("1+2*3") == "7"
    assert solve_line("(1+2)*3") == "9"
    # Left associativity
    assert solve_line("1-2-3") == "-4"
    assert solve_line("8/2/2") == "2"
    assert solve_line("10%4%3") == "2"
    # Unary minus
    assert solve_line("-7/2") == "-3"
    assert solve_line("7/-2") == "-3"
    assert solve_line("- -5") == "5"
    assert solve_line("--5") == "5"
    assert solve_line("-(-5)") == "5"
    # Remainder sign of left operand
    assert solve_line("-7%3") == "-1"
    assert solve_line("7%-3") == "1"
    assert solve_line("-7%-3") == "-1"
    # Identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = trunc_div(a, b)
            r = trunc_mod(a, b)
            assert q * b + r == a, (a, b, q, r)
    # Division by zero
    assert solve_line("1/0") == "ERR div0"
    assert solve_line("1%0") == "ERR div0"
    assert solve_line("5/(2-2)") == "ERR div0"
    # Syntax checked before evaluation
    assert solve_line("1/0+") == "ERR parse"
    assert solve_line("2*(3") == "ERR parse"
    assert solve_line("") == "ERR parse"  # empty isn't valid expression
    assert solve_line("   ") == "ERR parse"
    assert solve_line("1 2") == "ERR parse"
    assert solve_line("1+") == "ERR parse"
    assert solve_line("()") == "ERR parse"
    assert solve_line("1++2") == "ERR parse"
    assert solve_line("abc") == "ERR parse"
    assert solve_line("1..2") == "ERR parse"
    # Spaces between tokens
    assert solve_line(" 1 + 2 * 3 ") == "7"
    assert solve_line("( 1 + 2 ) * 3") == "9"
    assert solve_line("- 7 / 2") == "-3"
    # Big integers (no overflow)
    big = "9" * 50
    assert solve_line(f"{big}*{big}") == str(int(big) * int(big))
    assert solve_line(f"({big}+1)-{big}") == "1"
    # Nested unary and parens
    assert solve_line("-(-(-1))") == "-1"
    assert solve_line("((((1))))") == "1"
    assert solve_line("2*-3") == "-6"
    assert solve_line("2--3") == "5"
    assert solve_line("2- -3") == "5"
    # % and / precedence same as *
    assert solve_line("10%3*2") == "2"   # (10%3)*2 = 1*2
    assert solve_line("10*3%4") == "2"   # (10*3)%4 = 30%4 = 2
    assert solve_line("100/10%3") == "1" # (100/10)%3 = 10%3 = 1
    # Truncation toward zero check with negatives
    assert solve_line("-1/2") == "0"
    assert solve_line("1/-2") == "0"
    assert solve_line("-3/2") == "-1"
    assert solve_line("3/-2") == "-1"
    # Remainder consistency with truncation
    assert solve_line("-1%2") == "-1"
    assert solve_line("1%-2") == "1"


# ---------- Main ----------

if __name__ == "__main__":
    out_lines = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if line.strip() == "":
            continue
        out_lines.append(solve_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")
