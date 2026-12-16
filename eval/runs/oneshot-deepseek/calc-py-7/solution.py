import sys

def tokenize(line):
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c.isspace():
            i += 1
        elif c in '+-*/%()':
            tokens.append(c)
            i += 1
        elif c.isdigit():
            j = i
            while j < n and line[j].isdigit():
                j += 1
            tokens.append(line[i:j])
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

    def next(self):
        t = self.peek()
        self.pos += 1
        return t

    def parse_expr(self):
        node = self.parse_term()
        if node is None:
            return None
        while self.peek() in ('+', '-'):
            op = self.next()
            right = self.parse_term()
            if right is None:
                return None
            node = (op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        if node is None:
            return None
        while self.peek() in ('*', '/', '%'):
            op = self.next()
            right = self.parse_unary()
            if right is None:
                return None
            node = (op, node, right)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.next()
            operand = self.parse_unary()
            if operand is None:
                return None
            return ('neg', operand)
        return self.parse_atom()

    def parse_atom(self):
        t = self.peek()
        if t is None:
            return None
        if t == '(':
            self.next()
            node = self.parse_expr()
            if node is None:
                return None
            if self.peek() != ')':
                return None
            self.next()
            return node
        if t.isdigit():
            self.next()
            return ('num', int(t))
        return None

def parse_line(line):
    tokens = tokenize(line)
    if tokens is None:
        return None
    parser = Parser(tokens)
    node = parser.parse_expr()
    if node is None or parser.pos != len(tokens):
        return None
    return node

class DivZero(Exception):
    pass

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
            raise DivZero()
        return trunc_div(a, b)
    if op == '%':
        if b == 0:
            raise DivZero()
        q = trunc_div(a, b)
        return a - q * b
    raise ValueError("bad op")

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        node = parse_line(line)
        if node is None:
            out.append('ERR parse')
            continue
        try:
            val = evaluate(node)
            out.append(str(val))
        except DivZero:
            out.append('ERR div0')
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
