import sys

def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        if s[i].isspace():
            i += 1
            continue
        if s[i] in '+-*/%()':
            tokens.append(s[i])
            i += 1
        elif s[i].isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(int(s[i:j]))
            i = j
        else:
            return None, f"Invalid character '{s[i]}' at position {i}"
    return tokens, None

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
    
    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None
    
    def consume(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok
    
    def parse_expr(self):
        result = self.parse_term()
        while True:
            tok = self.peek()
            if tok == '+':
                self.consume()
                right = self.parse_term()
                result = ('+', result, right)
            elif tok == '-':
                self.consume()
                right = self.parse_term()
                result = ('-', result, right)
            else:
                break
        return result
    
    def parse_term(self):
        result = self.parse_unary()
        while True:
            tok = self.peek()
            if tok == '*':
                self.consume()
                right = self.parse_unary()
                result = ('*', result, right)
            elif tok == '/':
                self.consume()
                right = self.parse_unary()
                result = ('/', result, right)
            elif tok == '%':
                self.consume()
                right = self.parse_unary()
                result = ('%', result, right)
            else:
                break
        return result
    
    def parse_unary(self):
        tok = self.peek()
        if tok == '-':
            self.consume()
            operand = self.parse_unary()
            return ('u-', operand)
        else:
            return self.parse_atom()
    
    def parse_atom(self):
        tok = self.peek()
        if tok is None:
            raise SyntaxError("Unexpected end of input")
        if isinstance(tok, int):
            self.consume()
            return ('num', tok)
        elif tok == '(':
            self.consume()
            expr = self.parse_expr()
            tok2 = self.peek()
            if tok2 != ')':
                raise SyntaxError("Expected ')'")
            self.consume()
            return expr
        else:
            raise SyntaxError(f"Unexpected token '{tok}'")

def evaluate(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    elif kind == 'u-':
        val = evaluate(node[1])
        return -val
    elif kind == '+':
        left = evaluate(node[1])
        right = evaluate(node[2])
        return left + right
    elif kind == '-':
        left = evaluate(node[1])
        right = evaluate(node[2])
        return left - right
    elif kind == '*':
        left = evaluate(node[1])
        right = evaluate(node[2])
        return left * right
    elif kind == '/':
        left = evaluate(node[1])
        right = evaluate(node[2])
        if right == 0:
            raise ZeroDivisionError("division by zero")
        # Truncate toward zero
        q = abs(left) // abs(right)
        if (left < 0) ^ (right < 0):
            q = -q
        return q
    elif kind == '%':
        left = evaluate(node[1])
        right = evaluate(node[2])
        if right == 0:
            raise ZeroDivisionError("modulo by zero")
        # Remainder with sign of left operand
        q = abs(left) // abs(right)
        if (left < 0) ^ (right < 0):
            q = -q
        r = left - q * right
        return r
    else:
        raise ValueError(f"Unknown node type: {kind}")

def process_line(line):
    line = line.rstrip('\n\r')
    if not line.strip():
        return None
    
    tokens, err = tokenize(line)
    if err is not None:
        return "ERR parse"
    
    parser = Parser(tokens)
    try:
        ast = parser.parse_expr()
        if parser.pos != len(parser.tokens):
            return "ERR parse"
    except SyntaxError:
        return "ERR parse"
    except Exception:
        return "ERR parse"
    
    try:
        result = evaluate(ast)
        return str(result)
    except ZeroDivisionError:
        return "ERR div0"
    except Exception:
        return "ERR parse"

def main():
    for line in sys.stdin:
        result = process_line(line)
        if result is not None:
            print(result)

if __name__ == '__main__':
    main()
