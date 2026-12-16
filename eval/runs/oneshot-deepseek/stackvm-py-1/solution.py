import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')

    # Parse lines into labels and instructions
    labels = {}
    instructions = []  # list of (opcode, operands, line_index)
    # We'll store label definitions with their instruction index
    label_defs = []  # (name, instr_index)
    instr_index = 0

    for raw in lines:
        # strip comment
        idx = raw.find('#')
        if idx != -1:
            raw = raw[:idx]
        line = raw.strip()
        if not line:
            continue
        # Check if label definition
        if line.endswith(':'):
            name = line[:-1]
            # validate name? assume valid per problem
            label_defs.append((name, instr_index))
            continue
        # instruction
        parts = line.split()
        opcode = parts[0]
        operands = parts[1:]
        instructions.append((opcode, operands))
        instr_index += 1

    # Validate: duplicate labels first
    seen = set()
    dup = False
    for name, _ in label_defs:
        if name in seen:
            dup = True
            break
        seen.add(name)
    if dup:
        print("ERR duplicate label")
        return

    # Build label map
    label_map = {}
    for name, idx in label_defs:
        label_map[name] = idx

    # Validate instructions
    def is_int(s):
        if not s:
            return False
        i = 0
        if s[0] == '-':
            if len(s) == 1:
                return False
            i = 1
        for c in s[i:]:
            if not ('0' <= c <= '9'):
                return False
        return True

    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }

    for opcode, operands in instructions:
        if opcode not in valid_ops:
            print("ERR bad instruction")
            return
        if len(operands) != valid_ops[opcode]:
            print("ERR bad instruction")
            return
        if opcode == 'push':
            if not is_int(operands[0]):
                print("ERR bad instruction")
                return
        if opcode in ('jmp', 'jz', 'call'):
            if operands[0] not in label_map:
                print("ERR unknown label")
                return

    # Execution
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n_instr = len(instructions)
    output = []

    def err(msg):
        for o in output:
            print(o)
        print(msg)
        return

    while True:
        if pc >= n_instr:
            break
        if pc < 0:
            # shouldn't happen
            break
        steps += 1
        if steps > 100000:
            err("ERR step limit")
            return

        opcode, operands = instructions[pc]

        if opcode == 'push':
            stack.append(int(operands[0]))
            pc += 1
        elif opcode == 'add':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif opcode == 'sub':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif opcode == 'mul':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif opcode == 'div':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err("ERR division by zero"); return
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1
        elif opcode == 'mod':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err("ERR division by zero"); return
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1
        elif opcode == 'lt':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif opcode == 'eq':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif opcode == 'dup':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.append(stack[-1])
            pc += 1
        elif opcode == 'swap':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif opcode == 'over':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack.append(stack[-2])
            pc += 1
        elif opcode == 'drop':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.pop()
            pc += 1
        elif opcode == 'print':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            output.append(str(stack.pop()))
            pc += 1
        elif opcode == 'jmp':
            pc = label_map[operands[0]]
        elif opcode == 'jz':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            v = stack.pop()
            if v == 0:
                pc = label_map[operands[0]]
            else:
                pc += 1
        elif opcode == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth"); return
            call_stack.append(pc + 1)
            pc = label_map[operands[0]]
        elif opcode == 'ret':
            if not call_stack:
                err("ERR return without call"); return
            pc = call_stack.pop()
        elif opcode == 'halt':
            break

    for o in output:
        print(o)

main()
