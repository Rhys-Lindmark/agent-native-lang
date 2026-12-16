import sys

def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
        elif c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(('num', int(s[i:j])))
            i = j
        elif c in '+-*/%()':
            tokens.append((c, c))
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
            if tok and tok[0] in '+-':
                self.advance()
                right = self.parse_term()
                node = (tok[0], node, right)
            else:
                break
        return node
    def parse_term(self):
        node = self.parse_unary()
        while True:
            tok = self.peek()
            if tok and tok[0] in '*/%':
                self.advance()
                right = self.parse_unary()
                node = (tok[0], node, right)
            else:
                break
        return node
    def parse_unary(self):
        tok = self.peek()
        if tok and tok[0] == '-':
            self.advance()
            operand = self.parse_unary()
            return ('neg', operand)
        return self.parse_atom()
    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("parse")
        if tok[0] == 'num':
            self.advance()
            return ('num', tok[1])
        if tok[0] == '(':
            self.advance()
            node = self.parse_expr()
            tok2 = self.peek()
            if tok2 is None or tok2[0] != ')':
                raise ValueError("parse")
            self.advance()
            return node
        raise ValueError("parse")

def parse(tokens):
    p = Parser(tokens)
    node = p.parse_expr()
    if p.pos != len(p.tokens):
        raise ValueError("parse")
    return node

class DivZero(Exception):
    pass

def evaluate(node):
    t = node[0]
    if t == 'num':
        return node[1]
    if t == 'neg':
        return -evaluate(node[1])
    a = evaluate(node[1])
    b = evaluate(node[2])
    if t == '+':
        return a + b
    if t == '-':
        return a - b
    if t == '*':
        return a * b
    if t == '/':
        if b == 0:
            raise DivZero()
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q
    if t == '%':
        if b == 0:
            raise DivZero()
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return a - q * b
    raise ValueError("parse")

def process(line):
    tokens = tokenize(line)
    if tokens is None:
        return "ERR parse"
    try:
        tree = parse(tokens)
    except ValueError:
        return "ERR parse"
    try:
        return str(evaluate(tree))
    except DivZero:
        return "ERR div0"

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
