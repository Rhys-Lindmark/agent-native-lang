import sys

def main():
    out = []
    for line in sys.stdin:
        s = line.strip()
        if not s:
            continue
        # Tokenize: we need to distinguish parse errors from div0,
        # so we parse fully first, building an AST, then evaluate.
        tokens = []
        i = 0
        n = len(s)
        ok = True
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
            elif c in '+-*/%()':
                tokens.append((c, None))
                i += 1
            else:
                ok = False
                break
        if not ok:
            out.append("ERR parse")
            continue

        # Recursive descent parser producing AST tuples.
        pos = [0]
        parse_error = [False]

        def peek():
            if pos[0] < len(tokens):
                return tokens[pos[0]][0]
            return None

        def advance():
            t = tokens[pos[0]]
            pos[0] += 1
            return t

        def parse_expr():
            node = parse_term()
            if node is None:
                return None
            while peek() in ('+', '-'):
                op = advance()[0]
                rhs = parse_term()
                if rhs is None:
                    return None
                node = ('bin', op, node, rhs)
            return node

        def parse_term():
            node = parse_unary()
            if node is None:
                return None
            while peek() in ('*', '/', '%'):
                op = advance()[0]
                rhs = parse_unary()
                if rhs is None:
                    return None
                node = ('bin', op, node, rhs)
            return node

        def parse_unary():
            if peek() == '-':
                advance()
                operand = parse_unary()
                if operand is None:
                    return None
                return ('neg', operand)
            return parse_atom()

        def parse_atom():
            t = peek()
            if t == 'num':
                return ('num', advance()[1])
            if t == '(':
                advance()
                node = parse_expr()
                if node is None:
                    return None
                if peek() != ')':
                    return None
                advance()
                return node
            return None

        ast = parse_expr()
        if ast is None or pos[0] != len(tokens):
            out.append("ERR parse")
            continue

        # Evaluate AST; detect div0.
        div0 = [False]

        def trunc_div(a, b):
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            return q

        def evaluate(node):
            kind = node[0]
            if kind == 'num':
                return node[1]
            if kind == 'neg':
                return -evaluate(node[1])
            # bin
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
                    div0[0] = True
                    return 0
                return trunc_div(a, b)
            if op == '%':
                if b == 0:
                    div0[0] = True
                    return 0
                q = trunc_div(a, b)
                return a - q * b
            return 0

        val = evaluate(ast)
        if div0[0]:
            out.append("ERR div0")
        else:
            out.append(str(val))

    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

main()
