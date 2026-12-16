import sys


def main():
    data = sys.stdin.read()
    lines = data.split('\n')

    # Lexing: strip comments and whitespace, skip empty lines
    tokens = []  # list of (kind, value) where kind is 'label' or 'instr'
    for raw in lines:
        # strip comment
        idx = raw.find('#')
        if idx != -1:
            raw = raw[:idx]
        raw = raw.strip()
        if raw == '':
            continue
        # Check if label definition: name: (only a label, possibly with trailing spaces already stripped)
        if raw.endswith(':'):
            name = raw[:-1]
            if is_label_name(name):
                tokens.append(('label', name))
                continue
        # otherwise instruction
        tokens.append(('instr', raw))

    # Build program: list of instructions (opcode, operands) and label map
    # Validate: duplicate labels first
    label_positions = {}  # name -> index in instructions list
    seen_labels = set()
    duplicate = False
    for kind, val in tokens:
        if kind == 'label':
            if val in seen_labels:
                duplicate = True
                break
            seen_labels.add(val)
    if duplicate:
        print("ERR duplicate label")
        return

    # Now build instructions and label map
    instructions = []  # list of (opcode, operands)
    labels = {}  # name -> instruction index
    for kind, val in tokens:
        if kind == 'label':
            labels[val] = len(instructions)
        else:
            parts = val.split()
            opcode = parts[0]
            operands = parts[1:]
            instructions.append((opcode, operands))

    # Validate instructions
    # opcode -> (min operands, max operands) ; exact count
    arity = {
        'push': 1,
        'add': 0, 'sub': 0, 'mul': 0,
        'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0,
        'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0,
        'jmp': 1, 'jz': 1, 'call': 1,
        'ret': 0,
        'halt': 0,
    }
    # First check bad instruction
    for opcode, operands in instructions:
        if opcode not in arity:
            print("ERR bad instruction")
            return
        if len(operands) != arity[opcode]:
            print("ERR bad instruction")
            return
        if opcode == 'push':
            if not is_integer(operands[0]):
                print("ERR bad instruction")
                return
    # Then check unknown labels
    for opcode, operands in instructions:
        if opcode in ('jmp', 'jz', 'call'):
            if operands[0] not in labels:
                print("ERR unknown label")
                return

    # Execution
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    output = []

    def err(msg):
        # print output so far then error
        for line in output:
            sys.stdout.write(line + '\n')
        sys.stdout.write(msg + '\n')
        sys.stdout.flush()
        sys.exit(0)

    while True:
        if pc >= len(instructions):
            break
        steps += 1
        if steps > 100000:
            err("ERR step limit")
        opcode, operands = instructions[pc]
        next_pc = pc + 1

        if opcode == 'push':
            stack.append(int(operands[0]))
        elif opcode == 'add':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
        elif opcode == 'sub':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
        elif opcode == 'mul':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
        elif opcode == 'div':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            if b == 0: err("ERR division by zero")
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
        elif opcode == 'mod':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            if b == 0: err("ERR division by zero")
            # remainder with sign of a
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
        elif opcode == 'lt':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
        elif opcode == 'eq':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
        elif opcode == 'dup':
            if len(stack) < 1: err("ERR stack underflow")
            stack.append(stack[-1])
        elif opcode == 'swap':
            if len(stack) < 2: err("ERR stack underflow")
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif opcode == 'over':
            if len(stack) < 2: err("ERR stack underflow")
            stack.append(stack[-2])
        elif opcode == 'drop':
            if len(stack) < 1: err("ERR stack underflow")
            stack.pop()
        elif opcode == 'print':
            if len(stack) < 1: err("ERR stack underflow")
            output.append(str(stack.pop()))
        elif opcode == 'jmp':
            next_pc = labels[operands[0]]
        elif opcode == 'jz':
            if len(stack) < 1: err("ERR stack underflow")
            v = stack.pop()
            if v == 0:
                next_pc = labels[operands[0]]
        elif opcode == 'call':
            if len(call_stack) >= 1000: err("ERR call depth")
            call_stack.append(pc + 1)
            next_pc = labels[operands[0]]
        elif opcode == 'ret':
            if not call_stack: err("ERR return without call")
            next_pc = call_stack.pop()
        elif opcode == 'halt':
            break

        pc = next_pc

    for line in output:
        sys.stdout.write(line + '\n')
    sys.stdout.flush()


def is_label_name(s):
    if not s:
        return False
    c = s[0]
    if not (c.isalpha() or c == '_'):
        return False
    for c in s[1:]:
        if not (c.isalnum() or c == '_'):
            return False
    return True


def is_integer(s):
    if not s:
        return False
    if s[0] == '-':
        s = s[1:]
        if not s:
            return False
    return all(c.isdigit() for c in s)


if __name__ == '__main__':
    main()
