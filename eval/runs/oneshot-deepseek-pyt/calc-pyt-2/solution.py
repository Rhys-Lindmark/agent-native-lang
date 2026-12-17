import sys

def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c in ' \t':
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
            tokens.append(('bad', c))
            i += 1
    return tokens

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return (None, None)

    def advance(self):
        tok = self.peek()
        self.pos += 1
        return tok

    # ---- syntax-only parsing (no evaluation, no division) ----

    def parse_syntax(self):
        self.expr_syntax()
        if self.pos != len(self.tokens):
            raise ParseError()

    def expr_syntax(self):
        self.term_syntax()
        while True:
            t = self.peek()[0]
            if t in ('+', '-'):
                self.advance()
                self.term_syntax()
            else:
                break

    def term_syntax(self):
        self.unary_syntax()
        while True:
            t = self.peek()[0]
            if t in ('*', '/', '%'):
                self.advance()
                self.unary_syntax()
            else:
                break

    def unary_syntax(self):
        t = self.peek()[0]
        if t == '-':
            self.advance()
            self.unary_syntax()
            return
        self.atom_syntax()

    def atom_syntax(self):
        t, v = self.peek()
        if t == 'num':
            self.advance()
            return
        if t == '(':
            self.advance()
            self.expr_syntax()
            if self.peek()[0] != ')':
                raise ParseError()
            self.advance()
            return
        raise ParseError()

    # ---- evaluation (assumes syntax already validated) ----

    def expr(self):
        val = self.term()
        while True:
            t = self.peek()[0]
            if t == '+':
                self.advance()
                val = val + self.term()
            elif t == '-':
                self.advance()
                val = val - self.term()
            else:
                break
        return val

    def term(self):
        val = self.unary()
        while True:
            t = self.peek()[0]
            if t == '*':
                self.advance()
                val = val * self.unary()
            elif t == '/':
                self.advance()
                rhs = self.unary()
                if rhs == 0:
                    raise ZeroDivisionError()
                val = trunc_div(val, rhs)
            elif t == '%':
                self.advance()
                rhs = self.unary()
                if rhs == 0:
                    raise ZeroDivisionError()
                val = trunc_mod(val, rhs)
            else:
                break
        return val

    def unary(self):
        t = self.peek()[0]
        if t == '-':
            self.advance()
            return -self.unary()
        return self.atom()

    def atom(self):
        t, v = self.peek()
        if t == 'num':
            self.advance()
            return v
        if t == '(':
            self.advance()
            val = self.expr()
            self.advance()  # skip ')'
            return val
        raise ParseError()

def trunc_div(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q

def trunc_mod(a, b):
    return a - trunc_div(a, b) * b

def evaluate(line):
    tokens = tokenize(line)
    if any(t[0] == 'bad' for t in tokens):
        return 'ERR parse'
    # Phase 1: full syntax check
    p = Parser(tokens)
    try:
        p.parse_syntax()
    except ParseError:
        return 'ERR parse'
    # Phase 2: evaluation
    p2 = Parser(tokens)
    try:
        return str(p2.expr())
    except ZeroDivisionError:
        return 'ERR div0'

def selftest():
    assert evaluate('1+2*3') == '7'
    assert evaluate('(1+2)*3') == '9'
    assert evaluate('-7/2') == '-3'
    assert evaluate('7/-2') == '-3'
    assert evaluate('-7%3') == '-1'
    assert evaluate('7%-3') == '1'
    assert evaluate('1/0') == 'ERR div0'
    assert evaluate('1%0') == 'ERR div0'
    assert evaluate('2*(3') == 'ERR parse'
    assert evaluate('1/0+') == 'ERR parse'
    assert evaluate('') == 'ERR parse'
    assert evaluate('1 + 2 * 3') == '7'
    assert evaluate('---5') == '-5'
    assert evaluate('2-3-4') == '-5'
    assert evaluate('8/2/2') == '2'
    assert evaluate('100000000000000000000000*100000000000000000000000') == str(10**46)
    assert evaluate('1+') == 'ERR parse'
    assert evaluate('(1)') == '1'
    assert evaluate('((1+2))') == '3'
    assert evaluate('-(-(-3))') == '-3'
    assert evaluate('10%3') == '1'
    assert evaluate('-10%3') == '-1'
    assert evaluate('10%-3') == '1'
    assert evaluate('0/5') == '0'
    assert evaluate('5/1') == '5'
    for a in range(-10, 11):
        for b in list(range(-5, 0)) + list(range(1, 6)):
            assert trunc_div(a, b) * b + trunc_mod(a, b) == a
    assert evaluate('1 2') == 'ERR parse'
    assert evaluate('abc') == 'ERR parse'
    assert evaluate('()') == 'ERR parse'
    assert evaluate('( 1 + 2 ) * 3') == '9'
    assert evaluate('1/0*') == 'ERR parse'
    assert evaluate('(1/0') == 'ERR parse'
    assert evaluate('1/(0)') == 'ERR div0'
    assert evaluate('1/(1-1)') == 'ERR div0'

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(evaluate(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

if __name__ == '__main__':
    main()
