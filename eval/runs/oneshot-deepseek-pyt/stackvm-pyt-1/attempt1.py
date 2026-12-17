import sys


def tokenize(line):
    # strip comment
    idx = line.find('#')
    if idx != -1:
        line = line[:idx]
    return line.strip()


def is_label(line):
    if not line.endswith(':'):
        return None
    name = line[:-1]
    if not name:
        return None
    if not (name[0].isalpha() or name[0] == '_'):
        return None
    for ch in name[1:]:
        if not (ch.isalnum() or ch == '_'):
            return None
    return name


def parse_int(s):
    # decimal, optional leading -
    if not s:
        return None
    t = s[1:] if s[0] == '-' else s
    if not t:
        return None
    if not t.isdigit():
        return None
    # ensure only ascii digits
    for ch in t:
        if ch < '0' or ch > '9':
            return None
    return int(s)


ARITH0 = {'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over', 'drop', 'print', 'ret', 'halt'}
ARITH1 = {'push', 'jmp', 'jz', 'call'}


def parse_program(text):
    """Return (instructions, labels) or raise ValueError with error message."""
    instructions = []  # list of (opcode, operands)
    labels = {}
    for raw in text.split('\n'):
        line = tokenize(raw)
        if not line:
            continue
        lbl = is_label(line)
        if lbl is not None:
            if lbl in labels:
                raise ValueError('ERR duplicate label')
            labels[lbl] = len(instructions)
            continue
        parts = line.split()
        op = parts[0]
        operands = parts[1:]
        instructions.append((op, operands, line))
    # validate instructions in order
    for op, operands, line in instructions:
        if op == 'push':
            if len(operands) != 1:
                raise ValueError('ERR bad instruction')
            if parse_int(operands[0]) is None:
                raise ValueError('ERR bad instruction')
        elif op in ('jmp', 'jz', 'call'):
            if len(operands) != 1:
                raise ValueError('ERR bad instruction')
        elif op in ARITH0:
            if operands:
                raise ValueError('ERR bad instruction')
        else:
            raise ValueError('ERR bad instruction')
    # unknown label check
    for op, operands, line in instructions:
        if op in ('jmp', 'jz', 'call'):
            if operands[0] not in labels:
                raise ValueError('ERR unknown label')
    return instructions, labels


def run(instructions, labels, out):
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instructions)

    def need(k):
        if len(stack) < k:
            raise RuntimeError('ERR stack underflow')

    while pc < n:
        steps += 1
        if steps > 100000:
            raise RuntimeError('ERR step limit')
        op, operands, _ = instructions[pc]
        if op == 'push':
            stack.append(parse_int(operands[0]))
            pc += 1
        elif op == 'add':
            need(2)
            b = stack.pop(); a = stack.pop()
            stack.append(a + b); pc += 1
        elif op == 'sub':
            need(2)
            b = stack.pop(); a = stack.pop()
            stack.append(a - b); pc += 1
        elif op == 'mul':
            need(2)
            b = stack.pop(); a = stack.pop()
            stack.append(a * b); pc += 1
        elif op == 'div':
            need(2)
            b = stack.pop(); a = stack.pop()
            if b == 0:
                raise RuntimeError('ERR division by zero')
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q); pc += 1
        elif op == 'mod':
            need(2)
            b = stack.pop(); a = stack.pop()
            if b == 0:
                raise RuntimeError('ERR division by zero')
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r); pc += 1
        elif op == 'lt':
            need(2)
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0); pc += 1
        elif op == 'eq':
            need(2)
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0); pc += 1
        elif op == 'dup':
            need(1)
            stack.append(stack[-1]); pc += 1
        elif op == 'swap':
            need(2)
            stack[-1], stack[-2] = stack[-2], stack[-1]; pc += 1
        elif op == 'over':
            need(2)
            stack.append(stack[-2]); pc += 1
        elif op == 'drop':
            need(1)
            stack.pop(); pc += 1
        elif op == 'print':
            need(1)
            out.append(str(stack.pop())); pc += 1
        elif op == 'jmp':
            pc = labels[operands[0]]
        elif op == 'jz':
            need(1)
            v = stack.pop()
            if v == 0:
                pc = labels[operands[0]]
            else:
                pc += 1
        elif op == 'call':
            if len(call_stack) >= 1000:
                raise RuntimeError('ERR call depth')
            call_stack.append(pc + 1)
            pc = labels[operands[0]]
        elif op == 'ret':
            if not call_stack:
                raise RuntimeError('ERR return without call')
            pc = call_stack.pop()
        elif op == 'halt':
            break


def execute(text):
    """Return list of output lines (including error line if any)."""
    out = []
    try:
        instructions, labels = parse_program(text)
    except ValueError as e:
        out.append(str(e))
        return out
    try:
        run(instructions, labels, out)
    except RuntimeError as e:
        out.append(str(e))
    return out


def selftest():
    # basic arithmetic
    r = execute("push 2\npush 3\nadd\nprint")
    assert r == ['5'], r
    r = execute("push 5\npush 3\nsub\nprint")
    assert r == ['2'], r
    r = execute("push 5\npush 3\nmul\nprint")
    assert r == ['15'], r
    # div truncation toward zero
    r = execute("push -7\npush 2\ndiv\nprint")
    assert r == ['-3'], r
    r = execute("push 7\npush -2\ndiv\nprint")
    assert r == ['-3'], r
    r = execute("push -7\npush -2\ndiv\nprint")
    assert r == ['3'], r
    # mod sign of a
    r = execute("push -7\npush 2\nmod\nprint")
    assert r == ['-1'], r
    r = execute("push 7\npush -2\nmod\nprint")
    assert r == ['1'], r
    r = execute("push -7\npush -2\nmod\nprint")
    assert r == ['-1'], r
    # identity (a div b)*b + (a mod b) = a
    for a in (-7, -1, 0, 1, 7):
        for b in (-3, -1, 1, 3):
            r = execute(f"push {a}\npush {b}\ndiv\npush {b}\nmul\npush {a}\npush {b}\nmod\nadd\nprint")
            assert r == [str(a)], (a, b, r)
    # lt / eq
    r = execute("push 2\npush 3\nlt\nprint")
    assert r == ['1'], r
    r = execute("push 3\npush 2\nlt\nprint")
    assert r == ['0'], r
    r = execute("push 3\npush 3\neq\nprint")
    assert r == ['1'], r
    # dup swap over drop
    r = execute("push 5\ndup\nadd\nprint")
    assert r == ['10'], r
    r = execute("push 1\npush 2\nswap\nprint\nprint")
    assert r == ['1', '2'], r
    r = execute("push 1\npush 2\nover\nprint\nprint\nprint")
    assert r == ['1', '2', '1'], r
    r = execute("push 1\npush 2\ndrop\nprint")
    assert r == ['1'], r
    # comments and empty lines
    r = execute("# comment\n\n  push 1  # trailing\nprint")
    assert r == ['1'], r
    # labels, jmp, jz
    r = execute("jmp end\npush 9\nprint\nend:\npush 1\nprint")
    assert r == ['1'], r
    r = execute("push 0\njz skip\npush 9\nprint\nskip:\npush 1\nprint")
    assert r == ['1'], r
    r = execute("push 1\njz skip\npush 9\nprint\nskip:\npush 1\nprint")
    assert r == ['9', '1'], r
    # call / ret
    r = execute("call f\nprint\nhalt\nf:\npush 42\nret")
    assert r == ['42'], r
    # halt stops
    r = execute("push 1\nprint\nhalt\npush 2\nprint")
    assert r == ['1'], r
    # implicit stop after last instruction
    r = execute("push 1\nprint")
    assert r == ['1'], r
    # errors: duplicate label
    r = execute("a:\na:\nhalt")
    assert r == ['ERR duplicate label'], r
    # bad instruction: unknown opcode
    r = execute("foo")
    assert r == ['ERR bad instruction'], r
    # bad instruction: wrong operand count
    r = execute("push 1 2")
    assert r == ['ERR bad instruction'], r
    r = execute("add 1")
    assert r == ['ERR bad instruction'], r
    # bad instruction: push operand not integer
    r = execute("push abc")
    assert r == ['ERR bad instruction'], r
    r = execute("push -")
    assert r == ['ERR bad instruction'], r
    # unknown label
    r = execute("jmp nowhere")
    assert r == ['ERR unknown label'], r
    r = execute("jz nowhere")
    assert r == ['ERR unknown label'], r
    r = execute("call nowhere")
    assert r == ['ERR unknown label'], r
    # error ordering: duplicate label checked before bad instruction
    r = execute("a:\nfoo\na:")
    assert r == ['ERR duplicate label'], r
    # bad instruction before unknown label
    r = execute("foo\njmp nowhere")
    assert r == ['ERR bad instruction'], r
    # runtime: stack underflow
    r = execute("push 1\nprint\nadd")
    assert r == ['1', 'ERR stack underflow'], r
    r = execute("dup")
    assert r == ['ERR stack underflow'], r
    r = execute("swap")
    assert r == ['ERR stack underflow'], r
    r = execute("over")
    assert r == ['ERR stack underflow'], r
    r = execute("drop")
    assert r == ['ERR stack underflow'], r
    r = execute("print")
    assert r == ['ERR stack underflow'], r
    r = execute("jz x\nx:\nhalt")
    assert r == ['ERR stack underflow'], r
    # division by zero
    r = execute("push 1\npush 0\ndiv")
    assert r == ['ERR division by zero'], r
    r = execute("push 1\npush 0\nmod")
    assert r == ['ERR division by zero'], r
    # return without call
    r = execute("ret")
    assert r == ['ERR return without call'], r
    # call depth
    prog = "call f\nhalt\nf:\ncall f\nret"
    r = execute(prog)
    assert r == ['ERR call depth'], r
    # step limit
    prog = "loop:\njmp loop"
    r = execute(prog)
    assert r == ['ERR step limit'], r
    # output printed before runtime error
    r = execute("push 1\nprint\npush 0\npush 0\ndiv")
    assert r == ['1', 'ERR division by zero'], r
    # big integers
    r = execute("push 123456789012345678901234567890\npush 2\nmul\nprint")
    assert r == ['246913578024691357802469135780'], r
    # label pointing to next instruction (empty body)
    r = execute("push 1\njmp end\nend:\nprint")
    assert r == ['1'], r
    # underscore label
    r = execute("_x:\npush 1\nprint")
    assert r == ['1'], r
    # label with digits
    r = execute("a1:\npush 1\nprint")
    assert r == ['1'], r


def main():
    data = sys.stdin.read()
    out = execute(data)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
