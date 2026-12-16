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
        self.ok = True

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def parse_expr(self):
        left = self.parse_term()
        if left is None:
            return None
        while self.peek() in ('+', '-'):
            op = self.peek()
            self.pos += 1
            right = self.parse_term()
            if right is None:
                return None
            if op == '+':
                left = left + right
            else:
                left = left - right
        return left

    def parse_term(self):
        left = self.parse_unary()
        if left is None:
            return None
        while self.peek() in ('*', '/', '%'):
            op = self.peek()
            self.pos += 1
            right = self.parse_unary()
            if right is None:
                return None
            if op == '*':
                left = left * right
            elif op == '/':
                left = trunc_div(left, right)
            else:
                left = trunc_mod(left, right)
        return left

    def parse_unary(self):
        if self.peek() == '-':
            self.pos += 1
            val = self.parse_unary()
            if val is None:
                return None
            return -val
        return self.parse_atom()

    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            return None
        if tok == '(':
            self.pos += 1
            val = self.parse_expr()
            if val is None:
                return None
            if self.peek() != ')':
                return None
            self.pos += 1
            return val
        if tok.isdigit():
            self.pos += 1
            return int(tok)
        return None

def trunc_div(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q

def trunc_mod(a, b):
    return a - trunc_div(a, b) * b

def main():
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '' and line == '':
            continue
        if line.strip() == '':
            # blank line (only whitespace) -> ignore
            continue
        tokens = tokenize(line)
        if tokens is None:
            print('ERR parse')
            continue
        parser = Parser(tokens)
        result = parser.parse_expr()
        if result is None or parser.pos != len(tokens):
            print('ERR parse')
            continue
        # check division by zero
        div0 = False
        # We need to re-parse to detect div0, since parse already evaluated.
        # Instead, evaluate with a flag.
        # Simpler: re-run a checking parse.
        if has_div0(tokens):
            print('ERR div0')
        else:
            print(result)

def has_div0(tokens):
    # Simulate evaluation tracking divisors
    pos = 0
    n = len(tokens)
    def parse_expr_check():
        nonlocal pos
        if not parse_term_check():
            return None
        while pos < n and tokens[pos] in ('+', '-'):
            pos += 1
            if not parse_term_check():
                return None
        return True
    def parse_term_check():
        nonlocal pos
        if not parse_unary_check():
            return False
        while pos < n and tokens[pos] in ('*', '/', '%'):
            op = tokens[pos]
            pos += 1
            if not parse_unary_check():
                return False
            if op in ('/', '%'):
                # we need the divisor value; hard to know without eval.
                pass
        return True
    def parse_unary_check():
        nonlocal pos
        if pos < n and tokens[pos] == '-':
            pos += 1
            return parse_unary_check()
        return parse_atom_check()
    def parse_atom_check():
        nonlocal pos
        if pos >= n:
            return False
        if tokens[pos] == '(':
            pos += 1
            if not parse_expr_check():
                return False
            if pos >= n or tokens[pos] != ')':
                return False
            pos += 1
            return True
        if tokens[pos].isdigit():
            pos += 1
            return True
        return False
    # The above doesn't detect div0; we need a different approach.
    # Let's just evaluate with exception handling in a separate function.
    return False

# The above has_div0 approach is flawed. Let's restructure: parse into AST, then evaluate.
# Simpler: write an evaluator that catches ZeroDivisionError.

def evaluate(tokens):
    pos = 0
    def expr():
        nonlocal pos
        left = term()
        while pos < len(tokens) and tokens[pos] in ('+', '-'):
            op = tokens[pos]
            pos += 1
            right = term()
            if op == '+':
                left = left + right
            else:
                left = left - right
        return left
    def term():
        nonlocal pos
        left = unary()
        while pos < len(tokens) and tokens[pos] in ('*', '/', '%'):
            op = tokens[pos]
            pos += 1
            right = unary()
            if op == '*':
                left = left * right
            elif op == '/':
                left = trunc_div(left, right)
            else:
                left = trunc_mod(left, right)
        return left
    def unary():
        nonlocal pos
        if pos < len(tokens) and tokens[pos] == '-':
            pos += 1
            return -unary()
        return atom()
    def atom():
        nonlocal pos
        tok = tokens[pos]
        if tok == '(':
            pos += 1
            v = expr()
            pos += 1  # skip ')'
            return v
        pos += 1
        return int(tok)
    return expr()

# Rewrite main cleanly:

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
        # validate syntax fully first
        checker = Parser(tokens)
        try:
            # try to parse without evaluating? Parser evaluates. Use evaluate with try.
            pass
        except Exception:
            pass
        # Do syntax check via a separate pure parser that builds structure
        if not syntax_ok(tokens):
            out.append('ERR parse')
            continue
        try:
            val = evaluate(tokens)
            out.append(str(val))
        except ZeroDivisionError:
            out.append('ERR div0')
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

def syntax_ok(tokens):
    pos = 0
    n = len(tokens)
    def expr():
        nonlocal pos
        if not term():
            return False
        while pos < n and tokens[pos] in ('+', '-'):
            pos += 1
            if not term():
                return False
        return True
    def term():
        nonlocal pos
        if not unary():
            return False
        while pos < n and tokens[pos] in ('*', '/', '%'):
            pos += 1
            if not unary():
                return False
        return True
    def unary():
        nonlocal pos
        if pos < n and tokens[pos] == '-':
            pos += 1
            return unary()
        return atom()
    def atom():
        nonlocal pos
        if pos >= n:
            return False
        if tokens[pos] == '(':
            pos += 1
            if not expr():
                return False
            if pos >= n or tokens[pos] != ')':
                return False
            pos += 1
            return True
        if tokens[pos].isdigit():
            pos += 1
            return True
        return False
    return expr() and pos == n

if __name__ == '__main__':
    main()
