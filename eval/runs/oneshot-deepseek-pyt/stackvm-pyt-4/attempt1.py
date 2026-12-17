import sys

class VMError(Exception):
    pass

def parse_program(text):
    lines = text.splitlines()
    # strip comments and whitespace, skip empties
    cleaned = []
    for line in lines:
        idx = line.find('#')
        if idx != -1:
            line = line[:idx]
        line = line.strip()
        if line:
            cleaned.append(line)

    # First pass: labels (name: at start of line, entire line is just label)
    labels = {}
    duplicate = False
    instructions = []  # list of (opcode, operands, lineno)
    for line in cleaned:
        if line.endswith(':') and ':' not in line[:-1]:
            name = line[:-1].strip()
            if is_label_name(name):
                if name in labels:
                    duplicate = True
                else:
                    labels[name] = len(instructions)
                continue
        # instruction
        parts = line.split()
        instructions.append(parts)

    if duplicate:
        raise VMError("ERR duplicate label")

    # Second pass: validate instructions
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0,
    }
    for parts in instructions:
        op = parts[0]
        if op not in valid_ops:
            raise VMError("ERR bad instruction")
        if len(parts) - 1 != valid_ops[op]:
            raise VMError("ERR bad instruction")
        if op == 'push':
            try:
                int(parts[1])
            except ValueError:
                raise VMError("ERR bad instruction")
        if op in ('jmp', 'jz', 'call'):
            if parts[1] not in labels:
                raise VMError("ERR unknown label")

    return labels, instructions


def is_label_name(name):
    if not name:
        return False
    if not (name[0].isalpha() or name[0] == '_'):
        return False
    for c in name[1:]:
        if not (c.isalnum() or c == '_'):
            return False
    return True


def run(labels, instructions, out):
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instructions)

    def pop():
        if not stack:
            raise VMError("ERR stack underflow")
        return stack.pop()

    while pc < n:
        steps += 1
        if steps > 100000:
            raise VMError("ERR step limit")
        parts = instructions[pc]
        op = parts[0]
        next_pc = pc + 1
        if op == 'push':
            stack.append(int(parts[1]))
        elif op == 'add':
            b = pop(); a = pop()
            stack.append(a + b)
        elif op == 'sub':
            b = pop(); a = pop()
            stack.append(a - b)
        elif op == 'mul':
            b = pop(); a = pop()
            stack.append(a * b)
        elif op == 'div':
            b = pop(); a = pop()
            if b == 0:
                raise VMError("ERR division by zero")
            # truncate toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
        elif op == 'mod':
            b = pop(); a = pop()
            if b == 0:
                raise VMError("ERR division by zero")
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(a - q * b)
        elif op == 'lt':
            b = pop(); a = pop()
            stack.append(1 if a < b else 0)
        elif op == 'eq':
            b = pop(); a = pop()
            stack.append(1 if a == b else 0)
        elif op == 'dup':
            if not stack:
                raise VMError("ERR stack underflow")
            stack.append(stack[-1])
        elif op == 'swap':
            if len(stack) < 2:
                raise VMError("ERR stack underflow")
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == 'over':
            if len(stack) < 2:
                raise VMError("ERR stack underflow")
            stack.append(stack[-2])
        elif op == 'drop':
            pop()
        elif op == 'print':
            v = pop()
            out.append(str(v))
        elif op == 'jmp':
            next_pc = labels[parts[1]]
        elif op == 'jz':
            v = pop()
            if v == 0:
                next_pc = labels[parts[1]]
        elif op == 'call':
            if len(call_stack) >= 1000:
                raise VMError("ERR call depth")
            call_stack.append(next_pc)
            next_pc = labels[parts[1]]
        elif op == 'ret':
            if not call_stack:
                raise VMError("ERR return without call")
            next_pc = call_stack.pop()
        elif op == 'halt':
            break
        pc = next_pc


def execute(text):
    out = []
    try:
        labels, instructions = parse_program(text)
    except VMError as e:
        return str(e)
    try:
        run(labels, instructions, out)
    except VMError as e:
        out.append(str(e))
    return "\n".join(out)


def selftest():
    # basic arithmetic and print
    assert execute("push 2\npush 3\nadd\nprint") == "5"
    # sub ordering
    assert execute("push 10\npush 3\nsub\nprint") == "7"
    # mul
    assert execute("push 4\npush 5\nmul\nprint") == "20"
    # div truncation toward zero
    assert execute("push -7\npush 2\ndiv\nprint") == "-3"
    assert execute("push 7\npush -2\ndiv\nprint") == "-3"
    assert execute("push -7\npush -2\ndiv\nprint") == "3"
    # mod sign of a
    assert execute("push -7\npush 2\nmod\nprint") == "-1"
    assert execute("push 7\npush -2\nmod\nprint") == "1"
    assert execute("push -7\npush -2\nmod\nprint") == "-1"
    # lt, eq
    assert execute("push 1\npush 2\nlt\nprint") == "1"
    assert execute("push 2\npush 2\nlt\nprint") == "0"
    assert execute("push 2\npush 2\neq\nprint") == "1"
    # dup, swap, over, drop
    assert execute("push 1\ndup\nadd\nprint") == "2"
    assert execute("push 1\npush 2\nswap\nsub\nprint") == "1"
    assert execute("push 1\npush 2\nover\nadd\nprint\nprint") == "3\n2"
    assert execute("push 1\npush 2\ndrop\nprint") == "1"
    # comments and blank lines
    assert execute("# comment\npush 1 # inline\n\nprint") == "1"
    # duplicate label
    assert execute("a:\na:\nhalt") == "ERR duplicate label"
    # bad instruction
    assert execute("foobar") == "ERR bad instruction"
    assert execute("push") == "ERR bad instruction"
    assert execute("push x") == "ERR bad instruction"
    assert execute("add 1") == "ERR bad instruction"
    # unknown label
    assert execute("jmp nowhere") == "ERR unknown label"
    assert execute("jz nowhere") == "ERR unknown label"
    assert execute("call nowhere") == "ERR unknown label"
    # stack underflow
    assert execute("add") == "ERR stack underflow"
    assert execute("push 1\nprint\nprint") == "1\nERR stack underflow"
    # division by zero
    assert execute("push 1\npush 0\ndiv") == "ERR division by zero"
    assert execute("push 1\npush 0\nmod") == "ERR division by zero"
    # return without call
    assert execute("ret") == "ERR return without call"
    # call depth
    prog = "start:\ncall start\n"
    assert execute(prog) == "ERR call depth"
    # step limit
    prog = "loop:\njmp loop\n"
    assert execute(prog) == "ERR step limit"
    # halt stops
    assert execute("push 1\nprint\nhalt\npush 2\nprint") == "1"
    # call/ret works
    assert execute("call f\nhalt\nf:\npush 42\nprint\nret") == "42"
    # label pointing to next instruction
    assert execute("push 1\njz skip\npush 2\nprint\nskip:\nhalt") == "2"
    # output so far then error
    assert execute("push 1\nprint\npush 0\ndiv") == "1\nERR division by zero"
    # over needs two
    assert execute("push 1\nover") == "ERR stack underflow"
    # swap needs two
    assert execute("push 1\nswap") == "ERR stack underflow"
    # dup underflow
    assert execute("dup") == "ERR stack underflow"


if __name__ == "__main__":
    data = sys.stdin.read()
    result = execute(data)
    if result:
        sys.stdout.write(result + "\n")
