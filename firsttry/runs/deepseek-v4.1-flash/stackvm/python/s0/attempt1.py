import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')

    # Lexing: strip comments, whitespace, skip empty lines
    tokens = []  # list of (kind, payload) kind='label' or 'instr'
    for raw in lines:
        # strip comment
        idx = raw.find('#')
        if idx != -1:
            raw = raw[:idx]
        s = raw.strip()
        if not s:
            continue
        # check if label definition: name:
        if s.endswith(':'):
            name = s[:-1].strip()
            # label name must be valid: letter or underscore, then letters/digits/underscores
            # We'll validate loosely; task says name = letter or underscore then letters digits underscores
            # We'll treat anything ending with ':' as label attempt
            tokens.append(('label', name))
        else:
            tokens.append(('instr', s))

    # Parse into labels and instructions
    labels = {}
    instructions = []  # list of (opcode, operands list, lineno maybe)
    duplicate_label = False

    i = 0
    n = len(tokens)
    while i < n:
        kind, payload = tokens[i]
        if kind == 'label':
            name = payload
            if name in labels:
                duplicate_label = True
            else:
                labels[name] = len(instructions)
            i += 1
        else:
            # instruction line: split by spaces
            parts = payload.split()
            opcode = parts[0]
            operands = parts[1:]
            instructions.append((opcode, operands))
            i += 1

    # Validation order:
    # 1. duplicate label
    if duplicate_label:
        print("ERR duplicate label")
        return

    # 2. scan instructions in order: bad instruction or unknown label
    # We'll determine which error comes first: bad instruction or unknown label
    # For each instruction in order, check if it's valid. If bad instruction -> ERR bad instruction.
    # If valid but references unknown label -> ERR unknown label.
    # But the check order: "scanning instructions in order, ERR bad instruction or ERR unknown label"
    # Means: for each instruction, first check if it's a bad instruction (unknown opcode, wrong operand count, push operand not int).
    # If it's a bad instruction, that's the error. Otherwise check label references.
    # So we iterate, and for each instruction: if bad -> error immediately. else if unknown label -> error immediately.
    # But careful: if an earlier instruction has unknown label and later has bad instruction, which error?
    # The spec says: "scanning instructions in order, `ERR bad instruction` ... or `ERR unknown label`"
    # Likely means: scan in order; for each instruction, if bad instruction -> that error; if unknown label -> that error.
    # So first problematic instruction determines the error type.

    valid_opcodes = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }

    def is_int(s):
        if not s:
            return False
        if s[0] == '-':
            return len(s) > 1 and s[1:].isdigit()
        return s.isdigit()

    for opcode, operands in instructions:
        # check bad instruction
        if opcode not in valid_opcodes:
            print("ERR bad instruction")
            return
        expected = valid_opcodes[opcode]
        if len(operands) != expected:
            print("ERR bad instruction")
            return
        if opcode == 'push':
            if not is_int(operands[0]):
                print("ERR bad instruction")
                return
        # check unknown label for jmp/jz/call
        if opcode in ('jmp', 'jz', 'call'):
            label = operands[0]
            if label not in labels:
                print("ERR unknown label")
                return

    # Execution
    stack = []
    call_stack = []
    pc = 0
    step_count = 0
    output = []

    def err(msg):
        if output:
            sys.stdout.write('\n'.join(output) + '\n')
        sys.stdout.write(msg + '\n')

    while True:
        if step_count >= 100000:
            err("ERR step limit")
            return
        if pc < 0 or pc >= len(instructions):
            # ran off end -> stop normally
            break
        step_count += 1
        opcode, operands = instructions[pc]
        next_pc = pc + 1

        if opcode == 'push':
            stack.append(int(operands[0]))
        elif opcode == 'add':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
        elif opcode == 'sub':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
        elif opcode == 'mul':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
        elif opcode == 'div':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err("ERR division by zero"); return
            # truncate toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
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
        elif opcode == 'lt':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
        elif opcode == 'eq':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
        elif opcode == 'dup':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.append(stack[-1])
        elif opcode == 'swap':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif opcode == 'over':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack.append(stack[-2])
        elif opcode == 'drop':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.pop()
        elif opcode == 'print':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            output.append(str(stack.pop()))
        elif opcode == 'jmp':
            next_pc = labels[operands[0]]
        elif opcode == 'jz':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            v = stack.pop()
            if v == 0:
                next_pc = labels[operands[0]]
        elif opcode == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth"); return
            call_stack.append(pc + 1)
            next_pc = labels[operands[0]]
        elif opcode == 'ret':
            if not call_stack:
                err("ERR return without call"); return
            next_pc = call_stack.pop()
        elif opcode == 'halt':
            break

        pc = next_pc

    # normal end
    if output:
        sys.stdout.write('\n'.join(output) + '\n')

if __name__ == '__main__':
    main()
