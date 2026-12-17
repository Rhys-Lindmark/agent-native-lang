import sys

def tokenize(s):
    """Tokenize the input string into a list of tokens.
    Tokens are: integers (as strings), operators '+', '-', '*', '/', '%', and parentheses '(', ')'.
    Returns None if there's an invalid character.
    """
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
            continue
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

def parse(tokens):
    """Parse the token list according to the grammar.
    Returns (success, ast_or_error)
    If success is False, returns (False, 'parse') or (False, 'div0') won't happen here since we only check syntax.
    Actually, this function only checks syntax and builds an AST. Evaluation errors (div0) are separate.
    We'll build an AST as nested tuples for evaluation later.
    
    Grammar:
      expr   := term (('+' | '-') term)*
      term   := unary (('*' | '/' | '%') unary)*
      unary  := '-' unary | atom
      atom   := non-negative decimal integer | '(' expr ')'
    
    Operators of equal precedence are left-associative.
    """
    pos = [0]  # mutable index
    
    def peek():
        if pos[0] < len(tokens):
            return tokens[pos[0]]
        return None
    
    def consume():
        tok = tokens[pos[0]]
        pos[0] += 1
        return tok
    
    def parse_expr():
        """expr := term (('+' | '-') term)*"""
        node = parse_term()
        if node is None:
            return None
        while True:
            t = peek()
            if t is None:
                break
            if t[0] in ('+', '-'):
                op = consume()[0]
                right = parse_term()
                if right is None:
                    return None
                node = ('binop', op, node, right)
            else:
                break
        return node
    
    def parse_term():
        """term := unary (('*' | '/' | '%') unary)*"""
        node = parse_unary()
        if node is None:
            return None
        while True:
            t = peek()
            if t is None:
                break
            if t[0] in ('*', '/', '%'):
                op = consume()[0]
                right = parse_unary()
                if right is None:
                    return None
                node = ('binop', op, node, right)
            else:
                break
        return node
    
    def parse_unary():
        """unary := '-' unary | atom"""
        t = peek()
        if t is None:
            return None
        if t[0] == '-':
            consume()
            operand = parse_unary()
            if operand is None:
                return None
            return ('unary_minus', operand)
        else:
            return parse_atom()
    
    def parse_atom():
        """atom := non-negative decimal integer | '(' expr ')'"""
        t = peek()
        if t is None:
            return None
        if t[0] == 'num':
            consume()
            return ('num', t[1])
        elif t[0] == '(':
            consume()
            node = parse_expr()
            if node is None:
                return None
            t2 = peek()
            if t2 is None or t2[0] != ')':
                return None
            consume()
            return node
        else:
            return None
    
    ast = parse_expr()
    if ast is None:
        return False, 'parse'
    # Check that all tokens were consumed
    if pos[0] != len(tokens):
        return False, 'parse'
    return True, ast

def evaluate(ast):
    """Evaluate the AST. Returns (value, error_type) where error_type is None on success, 'div0' on division by zero."""
    if ast[0] == 'num':
        return ast[1], None
    elif ast[0] == 'unary_minus':
        val, err = evaluate(ast[1])
        if err:
            return None, err
        return -val, None
    elif ast[0] == 'binop':
        op = ast[1]
        left_val, err1 = evaluate(ast[2])
        if err1:
            return None, err1
        right_val, err2 = evaluate(ast[3])
        if err2:
            return None, err2
        
        if op == '+':
            return left_val + right_val, None
        elif op == '-':
            return left_val - right_val, None
        elif op == '*':
            return left_val * right_val, None
        elif op == '/':
            if right_val == 0:
                return None, 'div0'
            # Truncate toward zero
            result = int(left_val / right_val)
            # For Python's // which floors, we need truncation toward zero
            # Using int() on float might have precision issues with very large numbers.
            # Better approach: use divmod or manual calculation
            # a/b truncated toward zero:
            q = abs(left_val) // abs(right_val)
            if (left_val < 0) ^ (right_val < 0):
                q = -q
            return q, None
        elif op == '%':
            if right_val == 0:
                return None, 'div0'
            # Remainder with sign of left operand, such that (a/b)*b + a%b == a
            # a % b = a - (a//b_truncated)*b
            q = abs(left_val) // abs(right_val)
            if (left_val < 0) ^ (right_val < 0):
                q = -q
            rem = left_val - q * right_val
            return rem, None
        else:
            raise ValueError(f"Unknown operator: {op}")
    else:
        raise ValueError(f"Unknown AST node type: {ast[0]}")

def main():
    for line in sys.stdin:
        line = line.rstrip('\n\r')
        if not line.strip():
            continue
        
        tokens = tokenize(line)
        if tokens is None:
            print("ERR parse")
            continue
        
        success, result = parse(tokens)
        if not success:
            print("ERR parse")
            continue
        
        value, err = evaluate(result)
        if err == 'div0':
            print("ERR div0")
        else:
            print(value)

if __name__ == '__main__':
    main()
