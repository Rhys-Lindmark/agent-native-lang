import sys

class ParseError(Exception):
    pass

class DivZeroError(Exception):
    pass

class Evaluator:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.tokens = self._tokenize(text)
        self.current_token_idx = 0

    def _tokenize(self, text):
        import re
        # Tokens: integers, operators, parentheses
        token_pattern = re.compile(r'\d+|[+\-*/%()]')
        tokens = []
        last_end = 0
        for match in token_pattern.finditer(text):
            # Check for illegal characters between tokens
            if match.start() > last_end:
                snippet = text[last_end:match.start()]
                if snippet.strip():
                    raise ParseError("Illegal character")
            tokens.append(match.group())
            last_end = match.end()
        
        if last_end < len(text):
            if text[last_end:].strip():
                raise ParseError("Illegal character")
        return tokens

    def peek(self):
        if self.current_token_idx < len(self.tokens):
            return self.tokens[self.current_token_idx]
        return None

    def consume(self):
        token = self.peek()
        self.current_token_idx += 1
        return token

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                node = node + right
            else:
                node = node - right
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.consume()
            right = self.parse_unary()
            if op == '*':
                node = node * right
            elif op == '/':
                if right == 0:
                    raise DivZeroError()
                # Truncate toward zero: int(a/b) in Python 3 does this
                node = int(node / right)
            elif op == '%':
                if right == 0:
                    raise DivZeroError()
                # Remainder with sign of left operand: a % b in C/Java
                # In Python, a % b has sign of b. 
                # We use: a % b = a - (int(a/b) * b)
                node = node - (int(node / right) * right)
        return node

    def parse_unary(self):
        if self.peek() == '-':
            self.consume()
            return -self.parse_unary()
        return self.parse_atom()

    def parse_atom(self):
        token = self.consume()
        if token is None:
            raise ParseError("Unexpected end of input")
        
        if token == '(':
            val = self.parse_expr()
            if self.consume() != ')':
                raise ParseError("Expected ')'")
            return val
        elif token.isdigit():
            return int(token)
        else:
            raise ParseError("Expected number or '('")

def solve():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        try:
            evaluator = Evaluator(line)
            result = evaluator.parse_expr()
            # Ensure the whole input was consumed
            if evaluator.current_token_idx != len(evaluator.tokens):
                print("ERR parse")
            else:
                print(result)
        except ParseError:
            print("ERR parse")
        except DivZeroError:
            print("ERR div0")
        except Exception:
            print("ERR parse")

if __name__ == "__main__":
    solve()

