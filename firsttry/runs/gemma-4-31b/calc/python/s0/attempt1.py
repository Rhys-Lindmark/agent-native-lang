import sys

def tokenize(s):
    """Tokenizes the input string into a list of meaningful components."""
    tokens = []
    i = 0
    while i < len(s):
        if s[i].isspace():
            i += 1
            continue
        if s[i].isdigit():
            num = ""
            while i < len(s) and s[i].isdigit():
                num += s[i]
                i += 1
            tokens.append(('NUM', int(num)))
            continue
        if s[i] in '+-*/%()':
            tokens.append(('OP', s[i]))
            i += 1
            continue
        else:
            # Invalid character
            return None
    return tokens

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self):
        token = self.peek()
        self.pos += 1
        return token

    def parse_expr(self):
        node = self.parse_term()
        if node is None: return None
        while self.peek() and self.peek()[1] in ('+', '-'):
            op = self.consume()[1]
            right = self.parse_term()
            if right is None: return None
            node = ('BINOP', op, node, right)
        return node

    def parse_term(self):
        node = self.parse_unary()
        if node is None: return None
        while self.peek() and self.peek()[1] in ('*', '/', '%'):
            op = self.consume()[1]
            right = self.parse_unary()
            if right is None: return None
            node = ('BINOP', op, node, right)
        return node

    def parse_unary(self):
        token = self.peek()
        if token and token[1] == '-':
            self.consume()
            node = self.parse_unary()
            if node is None: return None
            return ('UNOP', '-', node)
        return self.parse_atom()

    def parse_atom(self):
        token = self.consume()
        if token is None: return None
        if token[0] == 'NUM':
            return ('NUM', token[1])
        if token[1] == '(':
            node = self.parse_expr()
            if node is None: return None
            next_token = self.consume()
            if next_token is None or next_token[1] != ')':
                return None
            return node
        return None

def evaluate(node):
    """Evaluates the AST. Raises ZeroDivisionError for div0."""
    if node[0] == 'NUM':
        return node[1]
    if node[0] == 'UNOP':
        return -evaluate(node[2])
    
    left = evaluate(node[2])
    right = evaluate(node[3])
    op = node[1]
    
    if op == '+': return left + right
    if op == '-': return left - right
    if op == '*': return left * right
    if op == '/':
        if right == 0: raise ZeroDivisionError()
        # Python's // is floor division. Task requires truncation toward zero.
        # Use int(a/b) for truncation toward zero in Python 3.
        return int(left / right)
    if op == '%':
        if right == 0: raise ZeroDivisionError()
        # Task requires: (a/b)*b + a%b == a where / is truncate toward zero.
        # a%b = a - (truncate(a/b) * b)
        return left - (int(left / right) * right)

def solve():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        tokens = tokenize(line)
        if tokens is None:
            print("ERR parse")
            continue
        
        parser = Parser(tokens)
        ast = parser.parse_expr()
        
        # Valid if AST exists and all tokens were consumed
        if ast is None or parser.pos != len(tokens):
            print("ERR parse")
        else:
            try:
                print(evaluate(ast))
            except ZeroDivisionError:
                print("ERR div0")

if __name__ == "__main__":
    solve()
