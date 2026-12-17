import sys
import re

def parse_expr(tokens):
    value, tokens = parse_term(tokens)
    while tokens and tokens[0] in '+-':
        op = tokens.pop(0)
        rhs, tokens = parse_term(tokens)
        if op == '+':
            value += rhs
        else:
            value -= rhs
    return value, tokens

def parse_term(tokens):
    value, tokens = parse_unary(tokens)
    while tokens and tokens[0] in '*/%':
        op = tokens.pop(0)
        rhs, tokens = parse_unary(tokens)
        if op == '*':
            value *= rhs
        elif op == '/':
            if rhs == 0:
                raise ZeroDivisionError
            value = int(value / rhs)  # Truncate towards zero
        else:  # '%'
            if rhs == 0:
                raise ZeroDivisionError
            value = value - int(value / rhs) * rhs  # a % b = a - (a//b)*b with truncation towards zero
    return value, tokens

def parse_unary(tokens):
    if tokens and tokens[0] == '-':
        tokens.pop(0)
        value, tokens = parse_unary(tokens)
        return -value, tokens
    return parse_atom(tokens)

def parse_atom(tokens):
    if not tokens:
        raise SyntaxError
    token = tokens[0]
    if token == '(':
        tokens.pop(0)
        value, tokens = parse_expr(tokens)
        if not tokens or tokens.pop(0) != ')':
            raise SyntaxError
        return value, tokens
    if re.fullmatch(r'\d+', token):
        tokens.pop(0)
        return int(token), tokens
    raise SyntaxError

def tokenize(line):
    tokens = re.findall(r'[()+\-*/%]|\d+', line.replace(' ', ''))
    if any(not t for t in tokens):
        raise SyntaxError
    return tokens

def evaluate(line):
    try:
        tokens = tokenize(line)
        value, remaining = parse_expr(tokens)
        if tokens:
            raise SyntaxError
        return str(value)
    except ZeroDivisionError:
        return 'ERR div0'
    except (SyntaxError, IndexError):
        return 'ERR parse'

def main():
    for line in sys.stdin:
        line = line.strip()
        if line:
            print(evaluate(line))
    sys.exit(0)

if __name__ == '__main__':
    main()
