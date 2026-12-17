import sys


# ---------- Tokenizer ----------

def tokenize(s: str):
    """Return list of tokens or None if invalid character."""
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(('num', int(s[i:j])))
            i = j
            continue
        if c in '+-*/%()':
            tokens.append((c, c))
            i += 1
            continue
        return None
    return tokens


# ---------- Parser ----------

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
        while self.peek() is not None and self.peek()[0] in ('+', '-'):
            op = self.advance()[0]
            right = self.parse_term()
            node = (op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() is not None and self.peek()[0] in ('*', '/', '%'):
            op = self.advance()[0]
            right = self.parse_unary()
            node = (op, node, right)
        return node

    def parse_unary(self):
        if self.peek() is not None and self.peek()[0] == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise SyntaxError("unexpected end")
        kind = tok[0]
        if kind == 'num':
            self.advance()
            return ('num', tok[1])
        if kind == '(':
            self.advance()
            node = self.parse_expr()
            nxt = self.peek()
            if nxt is None or nxt[0] != ')':
                raise SyntaxError("expected )")
            self.advance()
            return node
        raise SyntaxError("unexpected token")


def parse(s: str):
    """Parse a line. Returns AST or None if invalid."""
    tokens = tokenize(s)
    if tokens is None:
        return None
    if not tokens:
        return None
    p = Parser(tokens)
    try:
        node = p.parse_expr()
    except SyntaxError:
        return None
    if p.pos != len(tokens):
        return None
    return node


# ---------- Evaluator ----------

class DivZero(Exception):
    pass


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
            raise DivZero()
        return trunc_div(left, right)
    if op == '%':
        if right == 0:
            raise DivZero()
        return trunc_mod(left, right)
    raise ValueError("bad node")


def process_line(line: str):
    ast = parse(line)
    if ast is None:
        return "ERR parse"
    try:
        return str(evaluate(ast))
    except DivZero:
        return "ERR div0"


# ---------- Self test ----------

def selftest():
    # Basic arithmetic and precedence
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    assert process_line("2*3+4") == "10"
    assert process_line("2+3*4") == "14"
    assert process_line("10-3-2") == "5"  # left assoc
    assert process_line("100/10/2") == "5"  # left assoc
    assert process_line("2*3%4") == "2"  # left assoc: (2*3)%4=2
    assert process_line("20%7%3") == "0"  # (20%7)%3 = 6%3 = 0
    # Unary minus
    assert process_line("-5") == "-5"
    assert process_line("--5") == "5"
    assert process_line("---5") == "-5"
    assert process_line("2*-3") == "-6"
    assert process_line("-2*-3") == "6"
    assert process_line("-(2+3)") == "-5"
    # Truncation toward zero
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
    for a in (-17, -5, 0, 5, 17):
        for b in (-3, -2, 2, 3):
            assert (trunc_div(a, b)) * b + trunc_mod(a, b) == a
    # Division by zero
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("5/(2-2)") == "ERR div0"
    assert process_line("1/0+") == "ERR parse"  # syntax checked first
    assert process_line("1%0+") == "ERR parse"
    # Parse errors
    assert process_line("2*(3") == "ERR parse"
    assert process_line("") == "ERR parse"
    assert process_line("   ") == "ERR parse"
    assert process_line("+5") == "ERR parse"
    assert process_line("5+") == "ERR parse"
    assert process_line("(5+3))") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("5 5") == "ERR parse"
    assert process_line("abc") == "ERR parse"
    # Spaces allowed
    assert process_line("  1 +  2 * 3  ") == "7"
    assert process_line("( 1 + 2 ) * 3") == "9"
    # Big integers
    assert process_line("99999999999999999999999999999999+1") == "100000000000000000000000000000000"
    # Negative zero-ish
    assert process_line("-0") == "0"
    assert process_line("0-0") == "0"


# ---------- Main ----------

if __name__ == "__main__":
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')
