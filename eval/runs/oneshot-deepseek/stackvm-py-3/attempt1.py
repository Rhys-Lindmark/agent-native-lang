import sys


def main():
    data = sys.stdin.read()
    lines = data.splitlines()

    # Parse lines: strip comments and whitespace, skip empty
    raw_lines = []
    for line in lines:
        idx = line.find('#')
        if idx != -1:
            line = line[:idx]
        line = line.strip()
        if line:
            raw_lines.append(line)

    # Separate labels from instructions
    # A label line is "name:" where name matches [A-Za-z_][A-Za-z0-9_]*
    def is_label(line):
        if not line.endswith(':'):
            return False
        name = line[:-1]
        if not name:
            return False
        if not (name[0].isalpha() or name[0] == '_'):
            return False
        for ch in name[1:]:
            if not (ch.isalnum() or ch == '_'):
                return False
        return True

    labels = {}  # name -> instruction index
    instructions = []  # list of (opcode, operands)
    duplicate_label = False

    for line in raw_lines:
        if is_label(line):
            name = line[:-1]
            if name in labels:
                duplicate_label = True
            else:
                labels[name] = len(instructions)
        else:
            parts = line.split()
            instructions.append(parts)

    if duplicate_label:
        print("ERR duplicate label")
        return

    # Validate instructions
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0,
    }
    label_ops = {'jmp', 'jz', 'call'}

    # First pass: bad instruction check (in order)
    for parts in instructions:
        op = parts[0]
        if op not in valid_ops:
            print("ERR bad instruction")
            return
        argc = valid_ops[op]
        if len(parts) - 1 != argc:
            print("ERR bad instruction")
            return
        if op == 'push':
            arg = parts[1]
            # Validate integer: optional leading '-', then digits
            s = arg
            if s.startswith('-'):
                s = s[1:]
            if not s or not s.isdigit():
                print("ERR bad instruction")
                return

    # Second pass: unknown label check (in order)
    for parts in instructions:
        op = parts[0]
        if op in label_ops:
            target = parts[1]
            if target not in labels:
                print("ERR unknown label")
                return

    # Execute
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instructions)

    def err(msg):
        sys.stdout.flush()
        print(msg)
        sys.exit(0)

    while pc < n:
        steps += 1
        if steps > 100000:
            err("ERR step limit")

        parts = instructions[pc]
        op = parts[0]

        if op == 'push':
            stack.append(int(parts[1]))
        elif op == 'add':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
        elif op == 'sub':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
        elif op == 'mul':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
        elif op == 'div':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                err("ERR division by zero")
            # Truncate toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
        elif op == 'mod':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                err("ERR division by zero")
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
        elif op == 'lt':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a < b else 0)
        elif op == 'eq':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a == b else 0)
        elif op == 'dup':
            if len(stack) < 1:
                err("ERR stack underflow")
            stack.append(stack[-1])
        elif op == 'swap':
            if len(stack) < 2:
                err("ERR stack underflow")
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == 'over':
            if len(stack) < 2:
                err("ERR stack underflow")
            stack.append(stack[-2])
        elif op == 'drop':
            if len(stack) < 1:
                err("ERR stack underflow")
            stack.pop()
        elif op == 'print':
            if len(stack) < 1:
                err("ERR stack underflow")
            print(stack.pop())
        elif op == 'jmp':
            pc = labels[parts[1]]
            continue
        elif op == 'jz':
            if len(stack) < 1:
                err("ERR stack underflow")
            v = stack.pop()
            if v == 0:
                pc = labels[parts[1]]
                continue
        elif op == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth")
            call_stack.append(pc + 1)
            pc = labels[parts[1]]
            continue
        elif op == 'ret':
            if not call_stack:
                err("ERR return without call")
            pc = call_stack.pop()
            continue
        elif op == 'halt':
            break

        pc += 1

    sys.stdout.flush()


if __name__ == '__main__':
    main()
