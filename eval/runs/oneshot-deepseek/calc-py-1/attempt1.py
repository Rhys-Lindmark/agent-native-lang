import sys

class ParseError(Exception):
    pass

class DivZero(Exception):
    pass

class Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.n = len(s)
        self.tokens = []
        self.pos = 0

    def tokenize(self):
        s = self.s
        i = 0
        n = len(s)
        toks = []
        while i < n:
            c = s[i]
            if c.isspace():
                i += 1
                continue
            if c.isdigit():
                j = i
                while j < n and s[j].isdigit():
                    j += 1
                toks.append(('num', int(s[i:j])))
                i = j
                continue
            if c in '+-*/%()':
                toks.append(('op', c))
                i += 1
                continue
            raise ParseError()
        return toks

    def parse(self):
        self.tokens = self.tokenize()
        self.pos = 0
        val = self.expr()
        if self.pos != len(self.tokens):
            raise ParseError()
        return val

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def next(self):
        if self.pos >= len(self.tokens):
            raise ParseError()
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def expr(self):
        val = self.term()
        while True:
            t = self.peek()
            if t and t[0] == 'op' and t[1] in '+-':
                op = self.next()[1]
                rhs = self.term()
                if op == '+':
                    val = val + rhs
                else:
                    val = val - rhs
            else:
                break
        return val

    def term(self):
        val = self.unary()
        while True:
            t = self.peek()
            if t and t[0] == 'op' and t[1] in '*/%':
                op = self.next()[1]
                rhs = self.unary()
                if op == '*':
                    val = val * rhs
                elif op == '/':
                    if rhs == 0:
                        raise DivZero()
                    # truncate toward zero
                    q = abs(val) // abs(rhs)
                    if (val < 0) != (rhs < 0):
                        q = -q
                    val = q
                else:  # '%'
                    if rhs == 0:
                        raise DivZero()
                    # remainder with sign of left operand
                    q = abs(val) // abs(rhs)
                    if (val < 0) != (rhs < 0):
                        q = -q
                    val = val - q * rhs
            else:
                break
        return val

    def unary(self):
        t = self.peek()
        if t and t[0] == 'op' and t[1] == '-':
            self.next()
            return -self.unary()
        return self.atom()

    def atom(self):
        t = self.next()
        if t[0] == 'num':
            return t[1]
        if t[0] == 'op' and t[1] == '(':
            val = self.expr()
            t2 = self.next()
            if not (t2[0] == 'op' and t2[1] == ')'):
                raise ParseError()
            return val
        raise ParseError()


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        # First, check syntax by parsing (but we need to avoid div0 during parse).
        # We'll parse into an AST-like evaluation, but we must check syntax fully
        # before evaluating. Approach: parse to AST, then evaluate.
        try:
            ast = parse_ast(line)
        except ParseError:
            out.append('ERR parse')
            continue
        try:
            val = evaluate(ast)
        except DivZero:
            out.append('ERR div0')
            continue
        out.append(str(val))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


# AST-based approach to separate parsing from evaluation
class ParseError(Exception):
    pass

class DivZero(Exception):
    pass

def tokenize(s):
    i = 0
    n = len(s)
    toks = []
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            toks.append(('num', int(s[i:j])))
            i = j
            continue
        if c in '+-*/%()':
            toks.append(('op', c))
            i += 1
            continue
        raise ParseError()
    return toks

class AstParser:
    def __init__(self, toks):
        self.toks = toks
        self.pos = 0

    def peek(self):
        if self.pos < len(self.toks):
            return self.toks[self.pos]
        return None

    def next(self):
        if self.pos >= len(self.toks):
            raise ParseError()
        t = self.toks[self.pos]
        self.pos += 1
        return t

    def parse(self):
        node = self.expr()
        if self.pos != len(self.toks):
            raise ParseError()
        return node

    def expr(self):
        node = self.term()
        while True:
            t = self.peek()
            if t and t[0] == 'op' and t[1] in '+-':
                op = self.next()[1]
                rhs = self.term()
                node = ('bin', op, node, rhs)
            else:
                break
        return node

    def term(self):
        node = self.unary()
        while True:
            t = self.peek()
            if t and t[0] == 'op' and t[1] in '*/%':
                op = self.next()[1]
                rhs = self.unary()
                node = ('bin', op, node, rhs)
            else:
                break
        return node

    def unary(self):
        t = self.peek()
        if t and t[0] == 'op' and t[1] == '-':
            self.next()
            return ('neg', self.unary())
        return self.atom()

    def atom(self):
        t = self.next()
        if t[0] == 'num':
            return ('num', t[1])
        if t[0] == 'op' and t[1] == '(':
            node = self.expr()
            t2 = self.next()
            if not (t2[0] == 'op' and t2[1] == ')'):
                raise ParseError()
            return node
        raise ParseError()

def parse_ast(line):
    toks = tokenize(line)
    return AstParser(toks).parse()

def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -evaluate(node[1])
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
            raise DivZero()
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q
    if op == '%':
        if b == 0:
            raise DivZero()
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return a - q * b
    raise ParseError()

if __name__ == '__main__':
    main()
