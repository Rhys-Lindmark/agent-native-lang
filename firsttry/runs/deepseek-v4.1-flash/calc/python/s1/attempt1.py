import sys

def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c.isspace():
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
        self.ok = True

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        t = self.peek()
        self.pos += 1
        return t

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.advance()
            right = self.parse_term()
            node = ('bin', op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.advance()
            right = self.parse_unary()
            node = ('bin', op, node, right)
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
            self.ok = False
            return None
        if t == '(':
            self.advance()
            node = self.parse_expr()
            if self.peek() != ')':
                self.ok = False
                return None
            self.advance()
            return node
        if t.isdigit():
            self.advance()
            return ('num', int(t))
        self.ok = False
        return None

    def parse(self):
        node = self.parse_expr()
        if self.pos != len(self.tokens):
            self.ok = False
        return node if self.ok else None

def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -evaluate(node[1])
    # bin
    op = node[1]
    a = evaluate(node[2])
    b = evaluate(node[3])
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        if b == 0:
            raise ZeroDivisionError
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q
    if op == '%':
        if b == 0:
            raise ZeroDivisionError
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return a - q * b
    raise ValueError

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        tokens = tokenize(line)
        if tokens is None:
            out.append('ERR parse')
            continue
        parser = Parser(tokens)
        tree = parser.parse()
        if tree is None:
            out.append('ERR parse')
            continue
        try:
            result = evaluate(tree)
            out.append(str(result))
        except ZeroDivisionError:
            out.append('ERR div0')
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
