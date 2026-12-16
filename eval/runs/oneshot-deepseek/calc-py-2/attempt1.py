import sys


def tokenize(s):
    tokens = []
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
            tokens.append(('num', int(s[i:j])))
            i = j
            continue
        if c in '+-*/%()':
            tokens.append((c, None))
            i += 1
            continue
        return None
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
        return None

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_expr(self):
        left = self.parse_term()
        while True:
            tok = self.peek()
            if tok is None:
                return left
            if tok[0] in ('+', '-'):
                self.advance()
                right = self.parse_term()
                if tok[0] == '+':
                    left = left + right
                else:
                    left = left - right
            else:
                return left

    def parse_term(self):
        left = self.parse_unary()
        while True:
            tok = self.peek()
            if tok is None:
                return left
            if tok[0] in ('*', '/', '%'):
                self.advance()
                right = self.parse_unary()
                op = tok[0]
                if op == '*':
                    left = left * right
                elif op == '/':
                    if right == 0:
                        raise ZeroDivisionError
                    left = int(left / right) if False else trunc_div(left, right)
                else:
                    if right == 0:
                        raise ZeroDivisionError
                    left = left - trunc_div(left, right) * right
            else:
                return left

    def parse_unary(self):
        tok = self.peek()
        if tok is None:
            raise ParseError
        if tok[0] == '-':
            self.advance()
            val = self.parse_unary()
            return -val
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise ParseError
        if tok[0] == 'num':
            self.advance()
            return tok[1]
        if tok[0] == '(':
            self.advance()
            val = self.parse_expr()
            close = self.peek()
            if close is None or close[0] != ')':
                raise ParseError
            self.advance()
            return val
        raise ParseError


def trunc_div(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def evaluate(line):
    tokens = tokenize(line)
    if tokens is None:
        return "ERR parse"
    parser = Parser(tokens)
    try:
        result = parser.parse_expr()
    except ParseError:
        return "ERR parse"
    if parser.pos != len(tokens):
        return "ERR parse"
    try:
        result = parser.parse_expr() if False else result
    except ZeroDivisionError:
        return "ERR div0"
    return str(result)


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
