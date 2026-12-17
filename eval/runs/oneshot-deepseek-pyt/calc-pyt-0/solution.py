import sys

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
            return None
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
            right = self.parse_term()
            node = (op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.advance()
            right = self.parse_unary()
            node = (op, node, right)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        t = self.peek()
        if t is None:
            raise ValueError("unexpected end")
        if t == '(':
            self.advance()
            node = self.parse_expr()
            if self.peek() != ')':
                raise ValueError("expected )")
            self.advance()
            return node
        if t.isdigit():
            self.advance()
            return ('num', int(t))
        raise ValueError("unexpected token")

def parse(tokens):
    p = Parser(tokens)
    node = p.parse_expr()
    if p.pos != len(p.tokens):
        raise ValueError("trailing tokens")
    return node

class DivZero(Exception):
    pass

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
        q = abs(left) // abs(right)
        if (left < 0) != (right < 0):
            q = -q
        return q
    if op == '%':
        if right == 0:
            raise DivZero()
        q = abs(left) // abs(right)
        if (left < 0) != (right < 0):
            q = -q
        return left - q * right
    raise ValueError("bad node")

def process(line):
    tokens = tokenize(line)
    if tokens is None:
        return "ERR parse"
    if not tokens:
        return "ERR parse"
    try:
        node = parse(tokens)
    except ValueError:
        return "ERR parse"
    try:
        return str(evaluate(node))
    except DivZero:
        return "ERR div0"

def selftest():
    # Basic arithmetic and precedence
    assert process("1+2*3") == "7"
    assert process("(1+2)*3") == "9"
    assert process("2*3+4") == "10"
    assert process("10-2-3") == "5"  # left assoc
    assert process("20/2/5") == "2"  # left assoc
    assert process("2-3+4") == "3"
    # Unary
    assert process("-7/2") == "-3"
    assert process("7/-2") == "-3"
    assert process("-7%3") == "-1"
    assert process("7%-3") == "1"
    assert process("--5") == "5"
    assert process("-(2+3)") == "-5"
    assert process("-(-5)") == "5"
    # Whitespace
    assert process(" 1 + 2 * 3 ") == "7"
    assert process("1+ 2") == "3"
    # Div by zero
    assert process("1/0") == "ERR div0"
    assert process("1%0") == "ERR div0"
    assert process("1/(2-2)") == "ERR div0"
    # Parse errors take precedence over div0
    assert process("1/0+") == "ERR parse"
    assert process("2*(3") == "ERR parse"
    assert process("1+") == "ERR parse"
    assert process("") == "ERR parse"
    assert process("()") == "ERR parse"
    assert process("1 2") == "ERR parse"
    # Big integers
    assert process("123456789012345678901234567890 * 2") == "246913578024691357802469135780"
    # Remainder identity
    a, b = -7, 3
    assert process(f"{a}/{b}") == "-2"
    assert process(f"{a}%{b}") == "-1"
    assert int(process(f"{a}/{b}")) * b + int(process(f"{a}%{b}")) == a
    # Nested unary in expressions
    assert process("-2*-3") == "6"
    assert process("-(3)") == "-3"

if __name__ == "__main__":
    selftest()
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')
