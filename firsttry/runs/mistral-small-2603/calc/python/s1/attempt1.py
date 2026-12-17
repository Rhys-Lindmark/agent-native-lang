import sys

def parse_expr(tokens):
    val, tokens = parse_term(tokens)
    while tokens and tokens[0] in '+-':
        op = tokens.pop(0)
        rhs, tokens = parse_term(tokens)
        if op == '+':
            val += rhs
        else:
            val -= rhs
    return val, tokens

def parse_term(tokens):
    val, tokens = parse_unary(tokens)
    while tokens and tokens[0] in '*/%':
        op = tokens.pop(0)
        rhs, tokens = parse_unary(tokens)
        if op == '*':
            val *= rhs
        elif op == '/':
            if rhs == 0:
                return None, None
            val = int(val / rhs) if (val >= 0) == (rhs >= 0) else -(-val // rhs)
        else:  # '%'
            if rhs == 0:
                return None, None
            val = val - int(val / rhs) * rhs
    return val, tokens

def parse_unary(tokens):
    if tokens and tokens[0] == '-':
        _, tokens = tokens[0], tokens[1:]
        val, tokens = parse_unary(tokens)
        return -val, tokens
    return parse_atom(tokens)

def parse_atom(tokens):
    if not tokens:
        return None, None
    if tokens[0] == '(':
        tokens.pop(0)
        val, tokens = parse_expr(tokens)
        if tokens and tokens[0] == ')':
            tokens.pop(0)
            return val, tokens
        return None, None
    if tokens[0].isdigit():
        num_str = tokens.pop(0)
        num = int(num_str)
        return num, tokens
    return None, None

def tokenize(line):
    tokens = []
    i = 0
    while i < len(line):
        c = line[i]
        if c.isspace():
            i += 1
            continue
        if c in '+-*/%()':
            tokens.append(c)
            i += 1
        elif c.isdigit():
            j = i
            while j < len(line) and line[j].isdigit():
                j += 1
            tokens.append(line[i:j])
            i = j
        else:
            return None
    return tokens

def evaluate_line(line):
    tokens = tokenize(line)
    if tokens is None:
        return 'ERR parse'
    if not tokens:
        return None
    val, rem = parse_expr(tokens)
    if val is None or rem:
        return 'ERR parse'
    return str(val)

def main():
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line:
            continue
        result = evaluate_line(line)
        if result is None:
            print('ERR parse')
        else:
            print(result)

if __name__ == '__main__':
    main()
