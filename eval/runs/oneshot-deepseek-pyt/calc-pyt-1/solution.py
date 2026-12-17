import sys


def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c in ' \t\r\n':
            i += 1
        elif c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(('num', int(s[i:j])))
            i = j
        elif c in '+-*/%()':
            tokens.append(('op', c))
            i += 1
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
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_expr(self):
        node = self.parse_term()
        while True:
            tok = self.peek()
            if tok and tok[0] == 'op' and tok[1] in '+-':
                self.advance()
                right = self.parse_term()
                node = (tok[1], node, right)
            else:
                break
        return node

    def parse_term(self):
        node = self.parse_unary()
        while True:
            tok = self.peek()
            if tok and tok[0] == 'op' and tok[1] in '*/%':
                self.advance()
                right = self.parse_unary()
                node = (tok[1], node, right)
            else:
                break
        return node

    def parse_unary(self):
        tok = self.peek()
        if tok and tok[0] == 'op' and tok[1] == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("unexpected end")
        if tok[0] == 'num':
            self.advance()
            return ('num', tok[1])
        if tok[0] == 'op' and tok[1] == '(':
            self.advance()
            node = self.parse_expr()
            tok2 = self.peek()
            if not (tok2 and tok2[0] == 'op' and tok2[1] == ')'):
                raise ValueError("expected )")
            self.advance()
            return node
        raise ValueError("unexpected token")


def parse(s):
    tokens = tokenize(s)
    if tokens is None:
        return None
    if len(tokens) == 0:
        return None
    p = Parser(tokens)
    try:
        node = p.parse_expr()
    except ValueError:
        return None
    if p.pos != len(tokens):
        return None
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
    raise ValueError("bad op")


def process_line(line):
    node = parse(line)
    if node is None:
        return "ERR parse"
    try:
        return str(evaluate(node))
    except DivZero:
        return "ERR div0"


def selftest():
    # Basic precedence
    assert process_line("1+2*3") == "7"
    assert process_line("(1+2)*3") == "9"
    # Left associativity of + and -
    assert process_line("1-2-3") == "-4"
    assert process_line("10-2+3") == "11"
    # Left associativity of * / %
    assert process_line("100/10/5") == "2"
    assert process_line("2*3*4") == "24"
    assert process_line("10%6%4") == "0"
    assert process_line("10%6") == "4"
    # Unary minus
    assert process_line("-5") == "-5"
    assert process_line("--5") == "5"
    assert process_line("---5") == "-5"
    assert process_line("- - 5") == "5"
    assert process_line("-3+5") == "2"
    assert process_line("2*-3") == "-6"
    assert process_line("2--3") == "5"
    # Truncation toward zero
    assert process_line("-7/2") == "-3"
    assert process_line("7/-2") == "-3"
    assert process_line("-7/-2") == "3"
    assert process_line("7/2") == "3"
    # Remainder sign follows left operand
    assert process_line("-7%3") == "-1"
    assert process_line("7%-3") == "1"
    assert process_line("-7%-3") == "-1"
    assert process_line("7%3") == "1"
    # Identity (a/b)*b + a%b == a
    for a in range(-10, 11):
        for b in range(-5, 6):
            if b == 0:
                continue
            q = process_line(f"{a}/{b}")
            r = process_line(f"{a}%{b}")
            assert int(q) * b + int(r) == a, (a, b, q, r)
    # Division by zero
    assert process_line("1/0") == "ERR div0"
    assert process_line("1%0") == "ERR div0"
    assert process_line("1/(2-2)") == "ERR div0"
    assert process_line("0/0") == "ERR div0"
    # Parse errors
    assert process_line("2*(3") == "ERR parse"
    assert process_line("") == "ERR parse"
    assert process_line("   ") == "ERR parse"
    assert process_line("1+") == "ERR parse"
    assert process_line("+1") == "ERR parse"
    assert process_line("1 2") == "ERR parse"
    assert process_line("(1)") == "1"
    assert process_line("((1))") == "1"
    assert process_line("1)") == "ERR parse"
    assert process_line("()") == "ERR parse"
    assert process_line("1a") == "ERR parse"
    # Syntax checked before evaluation
    assert process_line("1/0+") == "ERR parse"
    assert process_line("1/0)") == "ERR parse"
    # Spaces
    assert process_line(" 1 + 2 * 3 ") == "7"
    assert process_line("( 1 + 2 ) * 3") == "9"
    # Large integers
    assert process_line("1000000000000000000000000000000*1000000000000000000000000000000") == \
        str(1000000000000000000000000000000 * 1000000000000000000000000000000)
    # Nested unary
    assert process_line("-(-(-(3)))") == "-3"
    assert process_line("-(3+4)") == "-7"
    assert process_line("-2*-3") == "6"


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
